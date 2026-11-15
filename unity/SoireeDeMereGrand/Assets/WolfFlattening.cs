using UnityEngine;

public static class WolfFlattening
{
    public const float ImpactDuration = .18f;
    public const float HoldDuration = 1.3f;
    public const float RecoveryDuration = .32f;
    public const float Duration = ImpactDuration + HoldDuration + RecoveryDuration;

    public static bool IsFlat(float seconds) => seconds >= ImpactDuration &&
        seconds < ImpactDuration + HoldDuration;

    public static float StandingHeight(float seconds)
    {
        if (seconds < 0f || seconds >= Duration) return 1f;
        if (seconds < ImpactDuration)
            return Mathf.Lerp(1f, .24f, Mathf.SmoothStep(0f, 1f, seconds / ImpactDuration));
        if (IsFlat(seconds)) return 1f;
        float t = (seconds - ImpactDuration - HoldDuration) / RecoveryDuration;
        float overshoot = 1f + 2.70158f * Mathf.Pow(t - 1f, 3f) + 1.70158f * Mathf.Pow(t - 1f, 2f);
        return Mathf.LerpUnclamped(.24f, 1f, overshoot);
    }
}
