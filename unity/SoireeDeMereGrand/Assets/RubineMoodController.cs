using System;
using UnityEngine;

// Visual state only: never changes movement, damage, stamina or network visibility.
public sealed class RubineMoodController : MonoBehaviour
{
    public enum Mood { Neutral, Blink, Fatigue, Fear, Pain, Smile, Dead }
    [Serializable] public struct Variant { public Mood Mood; public Renderer Renderer; }
    public Variant[] Variants;
    public bool AutomaticBlink = true;
    public Mood Current { get; private set; }
    public int Changes { get; private set; }
    private bool dead, threat;
    private float stamina=1, painUntil, smileUntil, blinkUntil, nextBlink;
    private void OnEnable() { nextBlink=Time.time+3.2f; Apply(Mood.Neutral); }
    public void SetAlive(bool alive) { dead=!alive; var motor=GetComponentInParent<RubineLocomotionMotor>();if(motor!=null)motor.SetDead(dead);Evaluate(); }
    public void SetStamina(float value) { stamina=Mathf.Clamp01(value); Evaluate(); }
    public void SetVisibleThreat(bool value) { threat=value; Evaluate(); }
    public void NotifyDamage() { painUntil=Time.time+.65f; Evaluate(); }
    public void NotifyHappy(float seconds=1.5f) { smileUntil=Time.time+Mathf.Max(0,seconds); Evaluate(); }
    public void ResetState() { dead=false;threat=false;stamina=1;painUntil=smileUntil=blinkUntil=0;nextBlink=Time.time+3.2f;SetAlive(true); }
    private void Update() { Evaluate(); }
    public void Evaluate()
    {
        if(AutomaticBlink && Time.time>=nextBlink) { blinkUntil=Time.time+.12f;nextBlink=Time.time+4.1f; }
        Apply(dead ? Mood.Dead : Time.time<painUntil ? Mood.Pain : threat ? Mood.Fear : stamina<=.2f ? Mood.Fatigue :
            Time.time<smileUntil ? Mood.Smile : Time.time<blinkUntil ? Mood.Blink : Mood.Neutral);
    }
    public void Apply(Mood state)
    {
        if(Current!=state)Changes++;
        Current=state;
        if(Variants==null)return;
        foreach(var variant in Variants)if(variant.Renderer!=null)variant.Renderer.enabled=variant.Mood==state;
    }
}
