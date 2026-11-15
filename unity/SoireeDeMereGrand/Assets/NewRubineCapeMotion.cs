using UnityEngine;

// Drives only the separated back cape. The hood, collar and body keep their source rig.
public sealed class NewRubineCapeMotion : MonoBehaviour
{
    public RubineLocomotionMotor Motor;
    public NewRubineActions Actions;
    public SkinnedMeshRenderer Cape;
    public SkinnedMeshRenderer RestBody;
    public SkinnedMeshRenderer MovingBody;
    public float Weight { get; private set; }
    public bool ShowingRestBody { get; private set; }
    public bool Suppressed { get; set; }
    private int liftIndex=-1;
    private float velocity,stillTime;

    private void Start()
    {
        if(Cape!=null && Cape.sharedMesh!=null)
            liftIndex=Cape.sharedMesh.GetBlendShapeIndex("Cape_Soulevee");
        if(RestBody!=null && MovingBody!=null)
            ShowRest(true);
    }

    private void LateUpdate()
    {
        if(Motor==null || Cape==null || liftIndex<0)return;
        float movement=Mathf.Clamp01(Motor.Speed/Mathf.Max(.01f,Motor.RunSpeed));
        stillTime=Motor.Speed<.12f && (Actions==null || !Actions.Busy)?stillTime+Time.deltaTime:0;
        if(RestBody!=null && MovingBody!=null)
            ShowRest(stillTime>.18f);
        float target=4f+movement*80f;
        if(Actions!=null)
        {
            if(Actions.ActionName=="Montée")target=Mathf.Max(target,28f);
            else if(Actions.ActionName=="Saut" || Actions.ActionName=="Sortie" || Actions.ActionName=="Franchissement")target=Mathf.Max(target,86f);
        }
        Weight=Mathf.SmoothDamp(Weight,target,ref velocity,.15f);
        float flutter=movement*Mathf.Sin(Time.time*7.5f)*3.5f;
        Cape.SetBlendShapeWeight(liftIndex,Mathf.Clamp(Weight+flutter,0,95));
    }
    private void ShowRest(bool value)
    {
        ShowingRestBody=value;
        RestBody.enabled=value && !Suppressed;
        MovingBody.enabled=!value && !Suppressed;
        // Keep the separated panel visible over the original back at rest;
        // it covers the opening without touching Rubine's front mesh.
        Cape.enabled=!Suppressed;
    }
}
