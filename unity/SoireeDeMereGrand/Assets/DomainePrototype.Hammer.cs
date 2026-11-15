using UnityEngine;

public sealed partial class DomainePrototype
{
    private GameObject grandmaHammer;
    private int hammerComboStep;
    private float hammerStartedAt = -10f;
    private float hammerHitAt;
    private float hammerComboUntil;
    private bool hammerHitPending;
    private bool hammerQueued;
    private float wolfImpactStarted = -10f;
    private float wolfImpactUntil;
    private int wolfImpactStep;
    private bool wolfImpactActive;
    private float grabUntil;
    private float nextGrabAt;
    private LineRenderer grabbingCane;

    private void CreateGrandmaHammer()
    {
        grandmaHammer = AddImportedModel("Marteau", pelerineVisual.transform);
        if (grandmaHammer == null) return;
        grandmaHammer.transform.localScale = Vector3.one * .8f;
        hammerGrip=WeaponGrip(grandmaHammer);
    }

    private void StartHammerStrike()
    {
        if (!IsPelerine || RoundEnded || StaffThrowActive) return;
        if (Time.time < nextStrikeAt) { hammerQueued = true; return; }
        hammerComboStep = Time.time <= hammerComboUntil ? hammerComboStep % 4 + 1 : 1;
        hammerStartedAt = Time.time;
        nextStrikeAt = Time.time + (hammerComboStep == 4 ? .72f : .42f);
        hammerHitAt = Time.time + (hammerComboStep == 4 ? .38f : .18f);
        hammerHitPending = true;
        hammerQueued = false;
        hammerComboUntil = nextStrikeAt + .65f;
        grandmaMotion?.HoldPose("Walking",0f,nextStrikeAt-Time.time);
        if (hammerComboStep == 3)
            ComicWord.Show("FIOUUU", rubine.transform.position + Vector3.up * 1.6f, Color.white);
    }

    private void UpdateHammerCombat()
    {
        if (rubine == null) return;
        if (!IsPelerine || RoundEnded)
        {
            hammerHitPending = false;
            hammerQueued = false;
            EndCaneGrab();
            return;
        }
        if (hammerHitPending && Time.time >= hammerHitAt)
        {
            hammerHitPending = false;
            if (CanSeeWolf(2.2f))
            {
                Vector3 away = Vector3.ProjectOnPlane(wolf.transform.position - rubine.transform.position, Vector3.up).normalized;
                MoveOnDomaine(wolf, away * (hammerComboStep <= 2 ? .22f : .12f));
                ResetFlattenedWolf();
                if (wolfRenderers != null) SetWolfCamouflage(false);
                wolfImpactStarted = Time.time;
                wolfImpactUntil = Time.time + (hammerComboStep == 4 ? WolfFlattening.Duration : hammerComboStep == 3 ? .65f : .32f);
                wolfImpactStep = hammerComboStep;
                wolfImpactActive = true;
                wolfFrozenUntil = Mathf.Max(wolfFrozenUntil, wolfImpactUntil);
                PlayWolfAction("Chute");
                PlayRecordedSound("BoisImpact", wolf.transform.position, .7f);
                PlayRecordedSound("LoupHurlement", wolf.transform.position, .35f);
                ComicWord.Show(hammerComboStep == 4 ? "PAW !" : "POW !", wolf.transform.position + Vector3.up * 1.25f, new Color(1f,.75f,.12f));
                DamageWolf(1, "Marteau · combo " + hammerComboStep + "/4 · ½ cœur", byPelerine: true);
            }
        }
        if (hammerQueued && Time.time >= nextStrikeAt) StartHammerStrike();
        UpdateCaneGrab();
    }

    private void UpdateHammerPose()
    {
        if (grandmaHammer == null || grandmaContacts == null || !IsPelerine || grandmaHand == null) return;
        Vector3 right = rubine.transform.right;
        Vector3 forward = rubine.transform.forward;
        UpdateStaffThrowPose();
        float duration = hammerComboStep == 4 ? .72f : .42f;
        float t = (Time.time - hammerStartedAt) / duration;
        float jump = !RoundEnded && hammerComboStep == 4 && t >= 0f && t <= 1f
            ? Mathf.Sin(t * Mathf.PI) * .65f : 0f;
        pelerineVisual.transform.localPosition = Vector3.up * jump;
        Vector3 shoulder=grandmaContacts.Bone("RightArm").position;
        float reach=WeaponArmReach(true);
        Vector3 hand = shoulder + Vector3.up*.04f + right*.04f;
        Vector3 axis = (Vector3.up*.3f - forward).normalized;
        if (!RoundEnded && t >= 0f && t <= 1f)
        {
            float sweep = Mathf.SmoothStep(0f, 1f, t);
            grandmaContacts.LeanChest(hammerComboStep<=2?Vector3.up:right,
                hammerComboStep<=2?(hammerComboStep==1?1:-1)*Mathf.Lerp(-12f,12f,sweep):Mathf.Sin(t*Mathf.PI)*12f);
            if (hammerComboStep <= 2)
            {
                float side = Mathf.Lerp(.55f, -.55f, sweep) * (hammerComboStep == 1 ? 1f : -1f);
                hand = shoulder + forward*(reach*.7f) + right*(side*reach);
                axis = (forward * .9f + right * (side * 1.6f) + Vector3.up * .25f).normalized;
            }
            else if (hammerComboStep == 3)
            {
                hand = shoulder + forward*(reach*.5f) + Vector3.up*Mathf.Lerp(-reach*.7f,reach*.7f,sweep);
                axis = (forward * .7f + Vector3.up * Mathf.Lerp(-.4f,1f,sweep)).normalized;
            }
            else
            {
                hand = shoulder + forward*(reach*.6f) + Vector3.up*Mathf.Lerp(reach*.7f,-reach*.6f,sweep);
                axis = (forward * .7f + Vector3.up * Mathf.Lerp(1f,-.7f,sweep)).normalized;
            }
        }
        grandmaContacts.Hand(true, hand, hand + right - forward * .4f);
        AlignWeapon(grandmaHammer,hammerGrip,WeaponHandPoint(true),Quaternion.FromToRotation(Vector3.up,axis));
        if (grabUntil > Time.time)
        {
            Vector3 grabHand = rubine.transform.position + forward * .42f + Vector3.up * 1.05f - right * .2f;
            grandmaContacts.Hand(false, grabHand, grabHand - right);
        }
        UpdateHeldCanePose();
    }

    private void UpdateWolfImpactPose()
    {
        if (!wolfImpactActive || wolfVisual == null) return;
        if (Time.time >= wolfImpactUntil)
        {
            wolfVisual.transform.localScale = Vector3.one;
            wolfVisual.transform.localPosition = Vector3.zero;
            wolfVisual.transform.localRotation = Quaternion.identity;
            ResetFlattenedWolf();
            wolfImpactActive = false;
            return;
        }
        float t = Mathf.Clamp01((Time.time - wolfImpactStarted) / (wolfImpactUntil - wolfImpactStarted));
        wolfVisual.transform.localPosition = Vector3.zero;
        wolfVisual.transform.localRotation = Quaternion.identity;
        wolfVisual.transform.localScale = Vector3.one;
        if (wolfImpactStep == 3)
        {
            wolfVisual.transform.localPosition = Vector3.up * (Mathf.Sin(t * Mathf.PI) * 1.15f);
            wolfVisual.transform.localRotation = Quaternion.Euler(-25f * Mathf.Sin(t * Mathf.PI), 0f, 0f);
        }
        else if (wolfImpactStep == 4)
        {
            float seconds = Time.time - wolfImpactStarted;
            if (flattenedWolfModel == null)
            {
                wolfVisual.transform.localScale = new Vector3(1.6f,.15f,1.5f);
                return;
            }
            bool flat = WolfFlattening.IsFlat(seconds);
            flattenedWolfModel.SetActive(flat);
            normalWolfModel.SetActive(!flat && !IsAlpha);
            if (alphaWolfModel != null) alphaWolfModel.SetActive(!flat && IsAlpha);
            float height = WolfFlattening.StandingHeight(seconds);
            normalWolfModel.transform.localScale = new Vector3(1f, height, 1f);
            if (alphaWolfModel != null) alphaWolfModel.transform.localScale = new Vector3(1f, height, 1f);
        }
        else
            wolfVisual.transform.localRotation = Quaternion.Euler(0f,0f,
                (wolfImpactStep == 1 ? -1f : 1f) * 26f * Mathf.Sin(t * Mathf.PI));
    }

    private void GrabWolfWithCane()
    {
        if (!IsPelerine || RoundEnded || Time.time < nextGrabAt || staffProjectile != null ||
            staffReleaseAt > 0f || !CanSeeWolf(StaffRange)) return;
        grabUntil = Time.time + .45f;
        nextGrabAt = Time.time + 1.2f;
        wolfFrozenUntil = Mathf.Max(wolfFrozenUntil, grabUntil + .35f);
        if (grabbingCane == null)
        {
            var root = new GameObject("Canne extensible");
            root.transform.SetParent(transform, false);
            grabbingCane = root.AddComponent<LineRenderer>();
            grabbingCane.positionCount = 3;
            grabbingCane.startWidth = grabbingCane.endWidth = .055f;
            grabbingCane.sharedMaterial = SceneMaterial(Wood);
        }
        grabbingCane.gameObject.SetActive(true);
        heldStaff.gameObject.SetActive(false);
        ComicWord.Show("FIOUUU", wolf.transform.position + Vector3.up * 1.3f, Color.white);
    }

    private void UpdateCaneGrab()
    {
        if (grabUntil <= 0f) return;
        if (Time.time >= grabUntil || wolfHalfHearts == 0) { EndCaneGrab(); return; }
        Vector3 offset = rubine.transform.position - wolf.transform.position;
        offset.y = 0f;
        if (offset.magnitude > 1.25f)
            MoveOnDomaine(wolf, offset.normalized * Mathf.Min(18f * Time.deltaTime, offset.magnitude - 1.25f));
        Vector3 start = WeaponHandPoint(false);
        Vector3 end = wolf.transform.position + Vector3.up * .7f;
        grabbingCane.SetPosition(0,start);
        grabbingCane.SetPosition(1,end + Vector3.up * .25f);
        grabbingCane.SetPosition(2,end);
    }

    private void EndCaneGrab()
    {
        if (grabUntil <= 0f) return;
        grabUntil = 0f;
        if (grabbingCane != null) grabbingCane.gameObject.SetActive(false);
        if (heldStaff != null && staffProjectile == null) heldStaff.gameObject.SetActive(true);
    }

    private void ResetHammerCombat()
    {
        EndCaneGrab();
        hammerComboStep = 0;
        hammerStartedAt = -10f;
        hammerComboUntil = 0f;
        hammerHitPending = hammerQueued = wolfImpactActive = false;
        ResetFlattenedWolf();
        nextGrabAt = 0f;
        staffThrowStarted=-10f;staffReturning=false;
        if (wolfVisual != null)
        {
            wolfVisual.transform.localPosition = Vector3.zero;
            wolfVisual.transform.localRotation = Quaternion.identity;
            wolfVisual.transform.localScale = Vector3.one;
        }
        if (pelerineVisual != null) pelerineVisual.transform.localPosition = Vector3.zero;
    }

    private void ResetFlattenedWolf()
    {
        if (flattenedWolfModel != null) flattenedWolfModel.SetActive(false);
        if (normalWolfModel != null)
        {
            normalWolfModel.transform.localScale = Vector3.one;
            normalWolfModel.SetActive(!IsAlpha);
        }
        if (alphaWolfModel != null)
        {
            alphaWolfModel.transform.localScale = Vector3.one;
            alphaWolfModel.SetActive(IsAlpha);
        }
    }
}
