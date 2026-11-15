using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

public static class PelerineWolfReactionReview
{
    const string Key="PelerineWolfReactionPlayReview";
    static NewWolfPlayable wolf;
    static int stage;
    static float at;
    static Quaternion before;
    static Transform head;

    public static void Verify()
    {
        EditorSceneManager.OpenScene("Assets/Refonte/Essai_Loups_Jouable.unity");
        stage=0;SessionState.SetBool(Key,true);EditorApplication.update+=Tick;
        EditorApplication.isPlaying=true;
    }
    [InitializeOnLoadMethod] static void Resume()
    {if(SessionState.GetBool(Key,false))EditorApplication.update+=Tick;}

    static void Tick()
    {
        if(!SessionState.GetBool(Key,false) || !EditorApplication.isPlaying ||
           EditorApplication.isCompiling || Time.frameCount<8)return;
        if(stage==0)
        {
            wolf=Object.FindFirstObjectByType<NewWolfPlayable>();
            if(!wolf || !wolf.PelerineYelp){Fail("Loup ou cri non raccordé");return;}
            head=FindHead(wolf.Grey);before=head.rotation;
            wolf.ReceivePelerineImpact(Vector3.forward,0,false);
            at=Time.time;stage=1;return;
        }
        if(stage==1 && Time.time-at>.2f)
        {
            if(Quaternion.Angle(before,head.rotation)<8f){Fail("Le loup gris ne baisse pas la tête");return;}
            wolf.Session.Collect(wolf.PlayerId,NewBoostKind.AlphaStone,Time.time);
            if(!wolf.ActivateStone()){Fail("Alpha non activable");return;}
            at=Time.time;stage=2;return;
        }
        if(stage==2)
        {
            if(!wolf.Alpha.activeInHierarchy)
            {if(Time.time-at>6f)Fail("Alpha non visible");return;}
            head=FindHead(wolf.Alpha);before=head.rotation;
            wolf.ReceivePelerineImpact(Vector3.forward,0,false);
            at=Time.time;stage=3;return;
        }
        if(stage==3 && Time.time-at>.2f)
        {
            if(Quaternion.Angle(before,head.rotation)<8f){Fail("L'Alpha ne baisse pas la tête");return;}
            wolf.Session.Collect(wolf.PlayerId,NewBoostKind.CursedArm,Time.time);
            if(!wolf.ActivateCurse()){Fail("Loup maléfique non activable");return;}
            at=Time.time;stage=4;return;
        }
        if(stage==4)
        {
            if(!wolf.Malefic.activeInHierarchy)
            {if(Time.time-at>6f)Fail("Loup maléfique non visible");return;}
            wolf.ReceivePelerineImpact(Vector3.forward,0,false);
            at=Time.time;stage=5;return;
        }
        if(stage==5 && Time.time-at>.12f)
        {
            if(wolf.MutantAnimation.CurrentMotion!="Dégâts")
            {Fail("Réaction Rubine non appliquée au loup maléfique");return;}
            at=Time.time;stage=6;return;
        }
        if(stage==6 && Time.time-at>wolf.MutantAnimation.HurtClip.length+.4f)
        {
            if(wolf.MutantAnimation.CurrentMotion=="Dégâts")
            {Fail("La réaction du loup maléfique ne revient pas au repos");return;}
            Debug.Log("PELERINE_WOLF_REACTIONS_VERIFIED grey, alpha, mutant hurt and recovery");
            SessionState.SetBool(Key,false);EditorApplication.update-=Tick;
            EditorApplication.isPlaying=false;
            if(Application.isBatchMode)EditorApplication.Exit(0);
        }
    }
    static Transform FindHead(GameObject form)
    {
        foreach(var t in form.GetComponentsInChildren<Transform>(true))if(t.name=="head")return t;
        throw new System.Exception("Os de tête absent : "+form.name);
    }
    static void Fail(string reason)
    {
        Debug.LogError("PELERINE_WOLF_REACTION_FAILED "+reason);
        SessionState.SetBool(Key,false);EditorApplication.update-=Tick;
        EditorApplication.isPlaying=false;
        if(Application.isBatchMode)EditorApplication.Exit(1);
    }
}
