using UnityEngine;

public sealed partial class DomainePrototype
{
    private const float StaffThrowDuration=.85f;
    private const float StaffModelHeight=1.12f;
    private float staffThrowStarted=-10f;
    private bool staffReturning;
    private GameObject heldCaneModel;
    private Transform heldCaneGrip;
    private Transform hammerGrip;
    private Vector3 staffLaunchOrigin;
    private bool StaffThrowActive=>Time.time<staffThrowStarted+StaffThrowDuration;

    private static Transform WeaponGrip(GameObject model)
    {
        if(model==null)return null;
        foreach(Transform node in model.GetComponentsInChildren<Transform>(true))
            if(node.name=="GripAnchor")return node;
        return null;
    }
    private Vector3 WeaponHandPoint(bool right)
    {
        Transform hand=right?grandmaHand:grandmaLeftHand;
        if(hand==null)return rubine.transform.position+Vector3.up;
        Transform finger=grandmaContacts?.Bone((right?"Right":"Left")+"HandMiddle1");
        return finger!=null?Vector3.Lerp(hand.position,finger.position,.55f):hand.position;
    }
    private float WeaponArmReach(bool right)
    {
        string side=right?"Right":"Left";
        Transform arm=grandmaContacts?.Bone(side+"Arm"),forearm=grandmaContacts?.Bone(side+"ForeArm"),hand=grandmaContacts?.Bone(side+"Hand");
        return arm!=null&&forearm!=null&&hand!=null?(Vector3.Distance(arm.position,forearm.position)+Vector3.Distance(forearm.position,hand.position))*.9f:.3f;
    }
    private static void AlignWeapon(GameObject model,Transform socket,Vector3 hand,Quaternion rotation)
    {
        if(model==null)return;
        model.transform.rotation=rotation;
        model.transform.position+=hand-(socket!=null?socket.position:model.transform.position);
    }

    private void UpdateStaffThrowPose()
    {
        if(!StaffThrowActive || grandmaContacts==null)return;
        float t=Mathf.Clamp01((Time.time-staffThrowStarted)/StaffThrowDuration);
        Vector3 forward=rubine.transform.forward,right=rubine.transform.right;
        float drive=Mathf.SmoothStep(0,1,Mathf.InverseLerp(.38f,.59f,t));
        float recovery=Mathf.SmoothStep(0,1,Mathf.InverseLerp(.76f,1,t));
        Vector3 rest=grandmaLeftHand.position;
        grandmaContacts.LeanChest(right,Mathf.Lerp(Mathf.Lerp(-7f,10f,drive),0,recovery));
        Vector3 shoulder=grandmaContacts.Bone("LeftArm").position;
        float reach=WeaponArmReach(false);
        Vector3 windup=shoulder-forward*(reach*.65f)+Vector3.up*(reach*.35f);
        Vector3 released=shoulder+forward*(reach*.94f)+Vector3.up*(reach*.15f);
        Vector3 hand=t<.38f?Vector3.Lerp(rest,windup,Mathf.SmoothStep(0,1,t/.38f)):Vector3.Lerp(windup,released,drive);
        hand=Vector3.Lerp(hand,rest,recovery);
        grandmaContacts.Hand(false,hand,hand-right*.7f-forward*.2f);
    }

    private void UpdateHeldCanePose()
    {
        if(heldCaneModel==null || grandmaLeftHand==null || !IsPelerine)return;
        Quaternion rotation=Quaternion.LookRotation(rubine.transform.forward,Vector3.up);
        if(StaffThrowActive)
        {
            float t=(Time.time-staffThrowStarted)/StaffThrowDuration;
            float angle=Mathf.Lerp(-20f,65f,Mathf.SmoothStep(0,1,Mathf.InverseLerp(.35f,.59f,t)));
            rotation=Quaternion.AngleAxis(angle,rubine.transform.right)*rotation;
        }
        Vector3 palm=WeaponHandPoint(false);
        heldStaff.position=palm;
        AlignWeapon(heldCaneModel,heldCaneGrip,palm,rotation);
    }

    private bool UpdateReturningStaff()
    {
        if(!staffReturning || staffProjectile==null)return false;
        Vector3 target=heldCaneGrip!=null?heldCaneGrip.position:WeaponHandPoint(false);
        Vector3 offset=target-staffProjectile.transform.position;
        if(offset.magnitude<.18f)
        {
            Destroy(staffProjectile);staffProjectile=null;staffReturning=false;
            heldStaff.gameObject.SetActive(true);nextStaffAt=Time.time+StaffCooldown;
            return true;
        }
        staffProjectile.transform.position=Vector3.MoveTowards(staffProjectile.transform.position,target,22f*Time.deltaTime);
        staffProjectile.transform.rotation=Quaternion.FromToRotation(Vector3.up,offset.normalized);
        return true;
    }

    private void ResolveStaffImpact(Vector3 at)
    {
        FireAtlasEffect.Create("ExplosionCanne",transform,at,3.2f,4,false);
        Vector3 away=wolf.transform.position-rubine.transform.position;away.y=0;
        float force=away.magnitude<2.5f?1.1f:.25f;
        if(away.sqrMagnitude>.001f)MoveOnDomaine(wolf,away.normalized*force);
        wolfFrozenUntil=Mathf.Max(wolfFrozenUntil,Time.time+.35f);
        ReturnStaff();
        DamageWolf(3,"Lance de canne · le Loup perd 1½ cœur",byPelerine:true);
    }
}
