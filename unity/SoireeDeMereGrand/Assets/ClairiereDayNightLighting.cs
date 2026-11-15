using UnityEngine;
using UnityEngine.Rendering;

public sealed class ClairiereDayNightLighting : MonoBehaviour
{
    public Light Sun;
    public Light[] LanternLights;
    public bool NightAtStart;
    public Color DayAmbient=new Color(.23f,.30f,.33f);
    public Color NightAmbient=new Color(.028f,.043f,.072f);
    public float DaySunIntensity=.70f;
    public float NightSunIntensity=.12f;
    public float NightFogDensity=.008f;
    NewRubineActions actions;

    void OnEnable()
    {
        actions=FindFirstObjectByType<NewRubineActions>();
        if(actions!=null)
        {
            actions.NightChanged+=ApplyNight;
            ApplyNight(actions.IsNight);
        }
        else ApplyNight(NightAtStart);
    }
    void OnDisable()
    {
        if(actions!=null)actions.NightChanged-=ApplyNight;
    }
    public void ApplyNight(bool night)
    {
        RenderSettings.ambientMode=AmbientMode.Flat;
        RenderSettings.ambientLight=night?NightAmbient:DayAmbient;
        RenderSettings.fog=night;
        RenderSettings.fogMode=FogMode.ExponentialSquared;
        RenderSettings.fogColor=new Color(.035f,.055f,.085f);
        RenderSettings.fogDensity=night?NightFogDensity:0f;
        if(Sun!=null)
        {
            Sun.intensity=night?NightSunIntensity:DaySunIntensity;
            Sun.color=night?new Color(.38f,.53f,.8f):new Color(1,.88f,.73f);
        }
        if(LanternLights!=null)
            foreach(var light in LanternLights)if(light!=null)light.enabled=night;
    }
}
