using System;
using UnityEngine;

public sealed class ModelMotion : MonoBehaviour
{
    private Animation animationPlayer;
    private string current;
    private float actionUntil;

    private void Awake()
    {
        animationPlayer = GetComponentInChildren<Animation>(true);
        if (animationPlayer != null) animationPlayer.playAutomatically = false;
    }

    private AnimationState Find(string name)
    {
        if (animationPlayer == null) return null;
        foreach (AnimationState state in animationPlayer)
            if (state.name == name || state.name.EndsWith("|" + name, StringComparison.Ordinal))
                return state;
        return null;
    }

    public float PlayAction(string name, float speed = 1f)
    {
        AnimationState state = Find(name);
        if (state == null) return 0f;
        state.wrapMode = WrapMode.ClampForever;
        state.speed = speed;
        state.time = 0f;
        animationPlayer.CrossFade(state.name, 0.08f);
        current = state.name;
        float duration = state.length / speed;
        actionUntil = Time.time + duration;
        return duration;
    }

    public void HoldPose(string name,float normalizedTime,float seconds)
    {
        AnimationState state=Find(name);
        if(state==null)return;
        state.wrapMode=WrapMode.ClampForever;state.speed=0;
        animationPlayer.CrossFade(state.name,.08f);
        state.time=state.length*Mathf.Clamp01(normalizedTime);
        current=state.name;actionUntil=Time.time+seconds;
    }

    public void Locomotion(float speed, bool wolf, bool frozen, bool crouching = false, bool backwards = false)
    {
        if (!gameObject.activeInHierarchy || animationPlayer == null || Time.time < actionUntil) return;
        if (crouching)
        {
            AnimationState cover = Find("CrouchLookAroundBow");
            if (cover != null)
            {
                cover.wrapMode = WrapMode.ClampForever;
                cover.speed = 0f;
                if (current != cover.name)
                {
                    current = cover.name;
                    animationPlayer.CrossFade(current, 0.15f);
                    cover.time = cover.length * 0.45f;
                }
                return;
            }
        }
        string name = wolf ? (speed > 2.8f ? "Galop" : speed > 0.1f ? "Marche" : "Attente")
            : backwards ? "Walk_Backward" : speed > 3f ? "Running" : "Walking";
        AnimationState state = Find(name);
        if (state == null) return;
        state.wrapMode = WrapMode.Loop;
        state.speed = frozen || (!wolf && speed < 0.1f) ? 0f : 1f;
        if (current == state.name) return;
        current = state.name;
        animationPlayer.CrossFade(current, 0.12f);
    }

    public void ResetPlayback()
    {
        actionUntil = 0f;
        current = null;
        if (animationPlayer != null) animationPlayer.Stop();
    }
}
