using UnityEngine;

public sealed partial class DomainePrototype
{
    private bool rubineCrouching;
    private bool RubineInGrass => rubineCrouching && rubine != null && IsInTallGrass(rubine.transform.position);

    private void UpdateCrouching()
    {
        if (rubine == null) return;
        if (hidden || IsPelerine || GardenRideActive || heldFurniture != null || RoundEnded ||
            IsInPond(rubine.transform.position))
        {
            SetRubineCrouching(false);
            return;
        }
        if (!playingWolf && (Input.GetKeyDown(KeyCode.LeftControl) || Input.GetKeyDown(KeyCode.RightControl)))
        {
            ResetCelebration();
            SetRubineCrouching(!rubineCrouching);
        }
    }

    private void SetRubineCrouching(bool crouching)
    {
        if (rubine == null || rubineCrouching == crouching) return;
        if (!crouching && rubine.enabled)
        {
            rubine.enabled = false;
            Vector3 low = rubine.transform.position + Vector3.up * 0.35f;
            Vector3 high = rubine.transform.position + Vector3.up * 1.24f;
            bool blocked = Physics.CheckCapsule(low, high, rubine.radius,
                Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore);
            rubine.enabled = true;
            if (blocked) return;
        }
        rubineCrouching = crouching;
        rubine.height = crouching ? 0.92f : 1.55f;
        rubine.center = Vector3.up * (crouching ? 0.48f : 0.8f);
    }

    private bool TryBotGrassCover()
    {
        if (!nightStarted || IsPelerine || wolf == null) return false;
        float danger = Vector3.ProjectOnPlane(wolf.transform.position - rubine.transform.position,
            Vector3.up).sqrMagnitude;
        if (danger < 2.25f)
        {
            SetRubineCrouching(false);
            return false;
        }
        if (IsInTallGrass(rubine.transform.position))
        {
            SetRubineCrouching(danger < 144f);
            return rubineCrouching;
        }
        SetRubineCrouching(false);
        if (danger > DetectionRange * DetectionRange) return false;
        Vector3 closest = Vector3.zero;
        float distance = 64f;
        foreach (Vector3 patch in GrassPatches)
        {
            float candidate = (patch - rubine.transform.position).sqrMagnitude;
            if (candidate >= distance) continue;
            closest = patch;
            distance = candidate;
        }
        if (distance >= 64f) return false;
        MoveBotRubine(closest - rubine.transform.position, 3.25f);
        return true;
    }

    private void DrawCrouchControl()
    {
        if (playingWolf || hidden || IsPelerine || GardenRideActive || WolfInFridge || RoundEnded) return;
        var button = new Rect(16f, Screen.height - 251f, 174f, 34f);
        if (GUI.Button(button, rubineCrouching ? "Se relever [Ctrl]" : "S’accroupir [Ctrl]"))
        {
            ResetCelebration();
            SetRubineCrouching(!rubineCrouching);
        }
        if (RubineInGrass)
            GUI.Label(new Rect(16f, 110f, 280f, 28f), "Accroupie · dissimulée dans les herbes");
    }
}
