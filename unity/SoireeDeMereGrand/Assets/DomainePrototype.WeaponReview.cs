using UnityEngine;

public sealed partial class DomainePrototype
{
    public void BeginWeaponQualityReview()
    {
        playingWolf=false;
        if(rubine==null)Teleport(0);
        Destroy(staffProjectile);staffProjectile=null;staffReleaseAt=0;
        ResetHammerCombat();heldStaff.gameObject.SetActive(true);
        hearts=MaxHearts;wolfHalfHearts=WolfMaxHalfHearts;pelerineWon=false;
        BeginNight();
        wolf.gameObject.SetActive(true);
        if(wolfCorpse!=null)Destroy(wolfCorpse);
        hasShawl=true;TransformIntoPelerine();nextStaffAt=nextStrikeAt=0;
        rubine.enabled=false;rubine.transform.position=new Vector3(-3,0,-13);rubine.enabled=true;
        wolf.enabled=false;wolf.transform.position=new Vector3(-3,0,-6);wolf.enabled=true;
        rubine.transform.forward=Vector3.forward;wolf.transform.forward=Vector3.back;
        KeepWeaponQualityReviewReady();Physics.SyncTransforms();
    }

    public void KeepWeaponQualityReviewReady()
    {
        pelerineUntil=nightEndsAt=Time.time+3600;
        wolfFrozenUntil=Mathf.Max(wolfFrozenUntil,Time.time+1);
        wolfHalfHearts=WolfMaxHalfHearts;
    }

    public Vector3 WeaponReviewCenter()=>rubine==null||wolf==null?Vector3.zero:
        (rubine.transform.position+wolf.transform.position)*.5f+Vector3.up*.8f;
    public Camera WeaponReviewCamera=>sceneCamera;
}
