using UnityEngine;
using UnityEngine.Rendering;

// One animated skeleton, two interchangeable bodies and a separate cape.
public sealed class NewRubineWardrobe : MonoBehaviour
{
    public SkinnedMeshRenderer WithoutCape;
    public SkinnedMeshRenderer WithCape;
    public SkinnedMeshRenderer Cape;
    public SkinnedMeshRenderer OutlineBody,OutlineCape;
    public Material BodyMaterial,CapeMaterial,InvisibleBodyMaterial,InvisibleCapeMaterial;
    public NewBoostRole ViewerRole=NewBoostRole.Rubine;
    public bool IsLocalOwner=true;
    public bool WearingCape { get; private set; }
    public bool Invisible { get; private set; }
    public bool VisibleToViewer { get; private set; }=true;
    public SkinnedMeshRenderer ActiveBody => WearingCape?WithCape:WithoutCape;
    private bool initialized;

    public void Show(bool hasCape,bool invisible,bool pelerine,bool night)
    {
        if(WithoutCape==null || WithCape==null || Cape==null)return;
        WearingCape=hasCape || invisible;
        Invisible=invisible;
        VisibleToViewer=!pelerine && (!invisible ||
            (ViewerRole==NewBoostRole.Rubine && (IsLocalOwner || night)));
        WithoutCape.enabled=VisibleToViewer && !WearingCape;
        WithCape.enabled=VisibleToViewer && WearingCape;
        Cape.enabled=VisibleToViewer && WearingCape;
        bool showOutline=VisibleToViewer && invisible && night && ViewerRole==NewBoostRole.Rubine;
        if(OutlineBody!=null)OutlineBody.enabled=showOutline;
        if(OutlineCape!=null)OutlineCape.enabled=showOutline;
        WithoutCape.shadowCastingMode=ShadowCastingMode.On;
        WithCape.shadowCastingMode=invisible?ShadowCastingMode.Off:ShadowCastingMode.On;
        Cape.shadowCastingMode=invisible?ShadowCastingMode.Off:ShadowCastingMode.On;
        if(!initialized || WithCape.sharedMaterial!=(invisible?InvisibleBodyMaterial:BodyMaterial))
        {
            WithCape.sharedMaterial=invisible?InvisibleBodyMaterial:BodyMaterial;
            Cape.sharedMaterial=invisible?InvisibleCapeMaterial:CapeMaterial;
        }
        initialized=true;
    }
}
