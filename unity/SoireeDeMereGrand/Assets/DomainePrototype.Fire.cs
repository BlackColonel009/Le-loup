using UnityEngine;

public sealed partial class DomainePrototype
{
    private static readonly Vector3 DoorFireSpot = new Vector3(-8f, 0f, 5f);
    private static readonly Vector3[] FireEscapeDirections =
        { Vector3.left, Vector3.back, Vector3.right, Vector3.forward };
    private const float FireDamageInterval = 2f;
    private const int FireTurnsToEscape = 3;
    private const float FireLegDistance = 0.55f;
    private const float FireThresholdHalfDepth = 0.8f;
    private const float FireThresholdHalfWidth = 1.025f;
    private bool doorFireSpent;
    private bool alphaFireContactAnnounced;
    private GameObject doorFireMarker;
    private GameObject insideDoorFireMarker;
    private GameObject wolfFlames;
    private AudioClip wolfHowlClip;
    private float nextFireDamageAt;
    private Vector3 fireRunDirection;
    private float fireRunDistance;
    private int fireDirectionChanges;
    private float lastFireRunAt;
    private float nextFireBotTurnAt;
    private int fireBotDirection;
    private bool wolfFireHopping;

    private bool WolfBurning => nextFireDamageAt > 0f;
    private bool CanArmDoorFire => nightStarted && !hidden && !IsPelerine &&
        !doorFireSpent && doorFireMarker == null &&
        NearMainDoor(rubine, 2.5f);

    private void ArmDoorFire()
    {
        if (!CanArmDoorFire || RoundEnded) return;
        SetDoorFire();
        ShowNotice("Porte piégée · attire le Loup à travers l’entrée", 1.8f);
    }

    private void SetDoorFire()
    {
        doorFireMarker = Shape("Porte piégée au feu", PrimitiveType.Cube,
            DoorFireSpot + Vector3.up * 0.055f,
            new Vector3(2f * FireThresholdHalfWidth, 0.04f, 2f * FireThresholdHalfDepth),
            AlphaGold, false);
        insideDoorFireMarker = Instantiate(doorFireMarker, transform, false);
        insideDoorFireMarker.transform.localPosition =
            InteriorPoint(doorFireMarker.transform.localPosition);
    }

    private void CheckDoorFireContact()
    {
        if (doorFireMarker == null || DoorClosed) return;
        Vector3 offset = HouseLocal(wolf.transform.position) - DoorFireSpot;
        if (Mathf.Abs(offset.x) > FireThresholdHalfWidth + wolf.radius ||
            Mathf.Abs(offset.z) > FireThresholdHalfDepth + wolf.radius)
        {
            alphaFireContactAnnounced = false;
            return;
        }
        if (IsAlpha)
        {
            if (!alphaFireContactAnnounced)
            {
                alphaFireContactAnnounced = true;
                ShowNotice("L’Alpha franchit le feu · le piège reste armé", 1.6f);
            }
            return;
        }

        Destroy(doorFireMarker);
        Destroy(insideDoorFireMarker);
        doorFireMarker = null;
        insideDoorFireMarker = null;
        doorFireSpent = true;
        alphaFireContactAnnounced = false;
        nextFireDamageAt = Time.time + FireDamageInterval;
        lastFireRunAt = Time.time;
        fireRunDirection = Vector3.zero;
        fireRunDistance = 0f;
        fireDirectionChanges = 0;
        nextFireBotTurnAt = Time.time + 0.8f;
        fireBotDirection = 0;
        wolfWantsCamouflage = false;
        SetWolfCamouflage(false);
        wolfFlames = new GameObject("Flammes sur le Loup");
        wolfFlames.transform.SetParent(wolfVisual.transform, false);
        for (int i = -1; i <= 1; i++)
        {
            Shape("Flamme", PrimitiveType.Capsule, new Vector3(i * 0.23f, 0.98f, i * 0.29f),
                new Vector3(0.19f, 0.32f, 0.19f), i == 0 ? AlphaGold : Red,
                false, wolfFlames.transform);
        }
        PlayWolfHowl();
    }

    private void UpdateWolfFire()
    {
        if (!WolfBurning) return;
        if (Time.time >= nextFireDamageAt)
        {
            nextFireDamageAt += FireDamageInterval;
            PlayWolfHowl();
            DamageWolf(1, "Feu · le Loup perd ½ cœur");
            if (RoundEnded)
            {
                ExtinguishWolfFire(false);
                return;
            }
        }

        float flicker = Mathf.Sin(Time.time * 21f);
        wolfFlames.transform.localScale = new Vector3(1f, 1f + flicker * 0.16f, 1f);
        if (dancingVisual == wolfVisual.transform) return;
        if (Time.time - lastFireRunAt > 0.18f && !WolfInFridge)
        {
            float hop = Mathf.Sin(Time.time * 29f);
            wolfVisual.transform.localPosition = new Vector3(flicker * 0.07f, Mathf.Abs(hop) * 0.22f, 0f);
            wolfFireHopping = true;
        }
        else
        {
            StopFireHop();
        }
    }

    private void TrackFireRun(Vector3 movement)
    {
        lastFireRunAt = Time.time;
        Vector3 direction = movement.normalized;
        if (fireRunDirection == Vector3.zero)
        {
            fireRunDirection = direction;
        }
        else if (Vector3.Dot(fireRunDirection, direction) < 0.65f)
        {
            if (fireRunDistance >= FireLegDistance)
                fireDirectionChanges++;
            fireRunDirection = direction;
            fireRunDistance = 0f;
        }
        fireRunDistance += movement.magnitude;
        if (fireDirectionChanges >= FireTurnsToEscape && fireRunDistance >= FireLegDistance)
            ExtinguishWolfFire(true);
    }

    private void MoveBurningWolf()
    {
        if (Time.time >= nextFireBotTurnAt)
        {
            fireBotDirection = (fireBotDirection + 1) % FireEscapeDirections.Length;
            nextFireBotTurnAt = Time.time + 0.8f;
        }
        MoveWolf(FireEscapeDirections[fireBotDirection] * (3.7f * WolfTrapSpeed * Time.deltaTime));
    }

    private void StopFireHop()
    {
        if (!wolfFireHopping) return;
        wolfFireHopping = false;
        if (wolfVisual != null && dancingVisual != wolfVisual.transform)
            wolfVisual.transform.localPosition = Vector3.zero;
    }

    private void ExtinguishWolfFire(bool announce)
    {
        if (!WolfBurning) return;
        nextFireDamageAt = 0f;
        Destroy(wolfFlames);
        wolfFlames = null;
        StopFireHop();
        if (announce) ShowNotice("Les flammes sont éteintes", 1.5f);
    }

    private void ResetDoorFire()
    {
        ExtinguishWolfFire(false);
        Destroy(doorFireMarker);
        Destroy(insideDoorFireMarker);
        doorFireMarker = null;
        insideDoorFireMarker = null;
        doorFireSpent = false;
        alphaFireContactAnnounced = false;
    }

    private void PlayWolfHowl()
    {
        AudioClip recording = RecordedSound("LoupHurlement");
        if (recording != null)
        {
            if (Time.time < nextRecordedHowlAt) return;
            nextRecordedHowlAt = Time.time + recording.length + 1f;
            wolfAudio.PlayOneShot(recording, 0.75f);
            if (!pursuing) PlayWolfAction("Hurlement");
            return;
        }
        if (wolfHowlClip == null)
        {
            const int sampleRate = 22050;
            var samples = new float[12000];
            float phase = 0f;
            for (int i = 0; i < samples.Length; i++)
            {
                float progress = (float)i / samples.Length;
                float envelope = Mathf.Sin(progress * Mathf.PI);
                phase += (155f + envelope * 150f) * 2f * Mathf.PI / sampleRate;
                samples[i] = (Mathf.Sin(phase) + 0.28f * Mathf.Sin(2f * phase)) * envelope * 0.28f;
            }
            wolfHowlClip = AudioClip.Create("Hurlement du Loup", samples.Length, 1, sampleRate, false);
            wolfHowlClip.SetData(samples, 0);
        }
        wolfAudio.PlayOneShot(wolfHowlClip, 0.85f);
    }
}
