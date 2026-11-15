using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

public static class NewWolfPlayableVerification
{
    const string Key="WolfPlayableVerify";
    public static void InspectHitClip()
    {
        var clip=AssetDatabase.LoadAllAssetsAtPath("Assets/Refonte/RubineNouvelle/Knock_Down_1.fbx")
            .OfType<AnimationClip>().First(c=>!c.name.StartsWith("__preview__"));
        Debug.Log("WOLF_HIT_CURVES "+string.Join(" | ",AnimationUtility.GetCurveBindings(clip)
            .Where(b=>b.propertyName.Contains("T.") || b.propertyName.Contains("Position") || b.propertyName.Contains("Motion"))
            .Select(b=>b.path+":"+b.propertyName).Distinct()));
        if(Application.isBatchMode)EditorApplication.Exit(0);
    }
    static int phase;
    static bool testing;
    static bool biteCaptured,devourOpenCaptured,stationaryBiteChecked,pounceCaptured,devourPounceCaptured;
    static bool alphaFxCaptured,maleficFxCaptured,maleficSmokeCaptured,returnSmokeCaptured;
    static bool exactBiteCaptured,exactDevourCaptured;
    static float phaseStart;
    static void PlaceAtMouth(NewWolfPlayable wolf)
    {
        var chestOffset=wolf.Target.Chest
            ?wolf.Target.Chest.position-wolf.Target.transform.position
            :Vector3.up*.62f;
        var position=wolf.ActiveMouthPosition+wolf.transform.forward*.12f-chestOffset;
        position.y=0;
        wolf.Target.transform.position=position;
    }
    static void CheckRunBindings(NewWolfPlayable wolf)
    {
        var names=new[]{"Gris","AlphaNoir","Malefique"};
        var forms=new[]{wolf.Grey,wolf.Alpha,wolf.Malefic};
        for(int i=0;i<2;i++)
        {
            var clip=Resources.LoadAll<AnimationClip>("WolfRun/"+names[i]+"_Run")
                .FirstOrDefault(c=>!c.name.StartsWith("__preview__"));
            if(!clip)throw new Exception("Run clip absent: "+names[i]);
            var bindings=AnimationUtility.GetCurveBindings(clip);
            var paw=bindings.FirstOrDefault(b=>b.path.EndsWith("frontleg") &&
                b.propertyName.Contains("Rotation"));
            var animator=forms[i].GetComponentInChildren<Animator>(true);
            Debug.Log("WOLF_RUN_BINDING "+names[i]+" curves="+bindings.Length+
                " paw="+paw.path+" root="+(animator?animator.name:"missing"));
            if(string.IsNullOrEmpty(paw.path) || !animator || !animator.transform.Find(paw.path))
                throw new Exception("Run clip paw path does not match wolf rig: "+names[i]+" "+paw.path);
        }
    }
    static void CheckAttackBindings(NewWolfPlayable wolf)
    {
        if(!wolf.AttackClipsReady)throw new Exception("Wolf attack clips missing");
        foreach(var name in new[]{"Gris","AlphaNoir"})
        foreach(var kind in new[]{"Pounce","Devour"})
        {
            var clip=Resources.LoadAll<AnimationClip>("WolfAttack/"+name+"_"+kind)
                .FirstOrDefault(c=>!c.name.StartsWith("__preview__"));
            if(!clip || !AnimationUtility.GetCurveBindings(clip).Any(b=>b.path.EndsWith("frontleg")))
                throw new Exception("Wolf attack clip is unbound: "+name+" "+kind);
        }
        Debug.Log("WOLF_ATTACK_BINDINGS_VERIFIED quadrupeds=2 clips=4");
    }
    public static void Verify()
    {
        EditorSceneManager.OpenScene(NewWolfPlayableReview.Scene);
        SessionState.SetBool(Key,true);
        EditorApplication.isPlaying=true;
    }
    [InitializeOnLoadMethod]
    static void Resume()
    {
        if(SessionState.GetBool(Key,false))EditorApplication.update+=Step;
    }
    static void Step()
    {
        try{StepCore();}
        catch(Exception error)
        {
            Debug.LogError("WOLF_VERIFY_FAILED "+error);
            SessionState.EraseBool(Key);EditorApplication.update-=Step;
            EditorApplication.isPlaying=false;
            if(Application.isBatchMode)EditorApplication.delayCall+=()=>EditorApplication.Exit(1);
        }
    }
    static void StepCore()
    {
        if(!SessionState.GetBool(Key,false) || !EditorApplication.isPlaying)return;
        var wolf=UnityEngine.Object.FindFirstObjectByType<NewWolfPlayable>();
        if(!wolf || wolf.Session==null)return;
        if(!testing){CheckRunBindings(wolf);CheckAttackBindings(wolf);testing=true;phase=0;phaseStart=Time.time;wolf.SimulatedInput=Vector2.up;wolf.BeforeImpact+=CaptureExactImpact;}
        float elapsed=Time.time-phaseStart;
        if(phase==0 && elapsed>.65f)
        {
            if(wolf.Speed<2f)throw new Exception("Wolf failed to accelerate: "+wolf.Speed);
            if(!wolf.RunClipsReady || wolf.RunWeight<.4f)
                throw new Exception("Wolf gallop clip did not take over at running speed: "+wolf.RunWeight);
            Debug.Log("WOLF_ACCEL_VERIFIED speed="+wolf.Speed.ToString("0.00"));
            Capture(wolf,"wolf-grey-unity.png");
            if(!wolf.PressAttackAt(new Vector2(Screen.width-100,63)))
                throw new Exception("Running bite button did not buffer the approach");
            phase=10;phaseStart=Time.time;
            return;
        }
        if(phase==10)
        {
            if(!pounceCaptured && wolf.AttackElapsed>.16f && wolf.Target.Hearts==3)
            {Capture(wolf,"wolf-pounce-precontact.png");pounceCaptured=true;}
            if(wolf.Target.Hearts==2)
            {
                Capture(wolf,"wolf-bite-contact-side.png");
                Debug.Log("WOLF_APPROACH_BITE_VERIFIED position="+wolf.transform.position+
                    " mouth="+wolf.ActiveMouthPosition);
                wolf.SimulatedInput=Vector2.zero;phase=1;phaseStart=Time.time;
                return;
            }
            if(elapsed>.9f)throw new Exception("Running approach never reached bite contact");
        }
        if(phase==1 && !stationaryBiteChecked && elapsed>.9f)
        {
            if(wolf.Speed>1.8f)throw new Exception("Wolf failed to brake: "+wolf.Speed);
            if(!wolf.PressAttackAt(new Vector2(Screen.width-100,63)))
                throw new Exception("Bite button ignored while wolf stopped near Rubine: "+wolf.ActionMessage+
                    " wolf="+wolf.transform.position+" target="+wolf.Target.transform.position+
                    " time="+Time.time+" frame="+Time.frameCount);
            phase=11;phaseStart=Time.time;
            return;
        }
        if(phase==11)
        {
            if(wolf.Target.Hearts==1)
            {
                Debug.Log("WOLF_STOPPED_BUTTON_BITE_VERIFIED speed="+wolf.Speed.ToString("0.00"));
                wolf.Target.Hearts=3;stationaryBiteChecked=true;
                phase=12;phaseStart=Time.time;
                return;
            }
            if(elapsed>2.2f)throw new Exception("Stopped bite button never reached target");
        }
        if(phase==12 && elapsed>.85f)
        {
            wolf.Target.transform.position=new Vector3(3f,0,6f);
            wolf.Session.Collect(wolf.PlayerId,NewBoostKind.AlphaStone,Time.time);
            if(wolf.Session.IsAlpha(wolf.PlayerId,Time.time))throw new Exception("Alpha stone transformed on pickup");
            if(!wolf.ActivateStone())throw new Exception("Alpha stone button action failed");
            if(wolf.Session.IsAlpha(wolf.PlayerId,Time.time+21f))throw new Exception("Alpha stone should expire after 20s");
            phase=2;phaseStart=Time.time;
            return;
        }
        if(phase==1 && !biteCaptured && elapsed>.2f)
        {
            if(wolf.JawOpeningDegrees<10f)throw new Exception("Grey jaw did not open during bite: "+wolf.JawOpeningDegrees);
            Debug.Log("WOLF_BITE_RECOIL target_rotation="+wolf.Target.transform.rotation.eulerAngles);
            biteCaptured=true;Capture(wolf,"wolf-bite-unity.png");Capture(wolf,"wolf-bite-side.png");
        }
        if(phase==2 && elapsed>.55f && !alphaFxCaptured)
        {alphaFxCaptured=true;Capture(wolf,"wolf-alpha-transformation.png");}
        if(phase==2 && elapsed>1.65f)
        {
            if(wolf.FormName!="Alpha")throw new Exception("Alpha model not revealed after smoke");
            Capture(wolf,"wolf-alpha-unity.png");
            phase=3;phaseStart=Time.time;
            return;
        }
        if(phase==3)
        {
            wolf.Session.EndNight();wolf.Session.BeginNight();
            wolf.Session.Collect(wolf.PlayerId,NewBoostKind.AlphaHeart,Time.time);
            if(wolf.Session.IsAlpha(wolf.PlayerId,Time.time))throw new Exception("Alpha heart transformed on pickup");
            if(!wolf.ActivateHeart() || wolf.Session.SpeedMultiplier(wolf.PlayerId,Time.time)!=2f ||
               wolf.Session.SpeedMultiplier(wolf.PlayerId,Time.time+16f)!=1f)throw new Exception("Alpha heart 15s x2 failed");
            wolf.Session.EndNight();wolf.Session.BeginNight();
            if(!wolf.Session.Collect(wolf.PlayerId,NewBoostKind.CursedArm,Time.time))throw new Exception("Cursed arm pickup failed");
            if(wolf.Session.ExclusiveAlphaOwner!=null || wolf.Session.IsAlpha(wolf.PlayerId,Time.time) || wolf.Session.Actor(wolf.PlayerId).CursedArms!=1)
                throw new Exception("Cursed arm transformed on pickup");
            if(!wolf.ActivateCurse() || wolf.Session.Actor(wolf.PlayerId).CursedArms!=0)
                throw new Exception("Cursed arm button action failed");
            if(wolf.Session.SpeedMultiplier(wolf.PlayerId,Time.time)!=1f)throw new Exception("Cursed arm speed should remain normal");
            wolf.Session.Register("Loup rival",NewBoostRole.Wolf);
            wolf.Session.Collect("Loup rival",NewBoostKind.AlphaStone,Time.time);
            if(wolf.Session.ActivateAlphaStone("Loup rival",Time.time))throw new Exception("Exclusive alpha did not block rival");
            phase=4;phaseStart=Time.time;
            return;
        }
        if(phase==4 && elapsed>.55f && !maleficFxCaptured)
        {maleficFxCaptured=true;Capture(wolf,"wolf-malefic-transformation.png");}
        if(phase==4 && elapsed>.96f && !maleficSmokeCaptured)
        {maleficSmokeCaptured=true;Capture(wolf,"wolf-malefic-smoke.png");}
        if(phase==4 && elapsed>1.65f)
        {
            if(wolf.FormName!="Maléfique")throw new Exception("Cursed model not revealed after smoke");
            if(!wolf.MutantAnimation || wolf.CanDevour)throw new Exception("Mutant form must use its own clips and have no devour");
            Capture(wolf,"wolf-malefic-unity.png");
            wolf.Session.EndNight();phase=7;phaseStart=Time.time;
            return;
        }
        if(phase==40)
        {
            if(!devourPounceCaptured && wolf.AttackElapsed>.18f && wolf.Target.Hearts==3)
            {Capture(wolf,"wolf-devour-pounce.png");devourPounceCaptured=true;}
            if(wolf.Target.Hearts==1 && wolf.Target.Grabbed)
            {Capture(wolf,"wolf-devour-contact-side.png");phase=5;phaseStart=Time.time;return;}
            if(elapsed>.8f)throw new Exception("Devour never reached jaw impact and grip");
        }
        if(phase==5 && elapsed>.95f)
        {
            if(wolf.Target.Chest)
                Debug.Log("WOLF_GRIP_CONTACT chest="+wolf.Target.Chest.position+
                    " mouth="+wolf.ActiveMouthPosition+" distance="+
                    Vector3.Distance(wolf.Target.Chest.position,wolf.ActiveMouthPosition));
            Capture(wolf,"wolf-devour-unity.png");phase=6;
            Capture(wolf,"wolf-devour-side.png");
            return;
        }
        if(phase==5 && !devourOpenCaptured && elapsed>.15f)
        {
            if(wolf.JawOpeningDegrees<10f)throw new Exception("Malefic jaw did not open for grip: "+wolf.JawOpeningDegrees);
            devourOpenCaptured=true;Capture(wolf,"wolf-devour-open-unity.png");
        }
        if(phase==6 && elapsed>3.5f)
        {
            if(wolf.Target.Grabbed)throw new Exception("Rubine remained grabbed");
            wolf.Session.EndNight();
            if(wolf.Session.IsAlpha(wolf.PlayerId,Time.time) || wolf.Session.ExclusiveAlphaOwner!=null)throw new Exception("Cursed form persisted after night");
            phase=7;phaseStart=Time.time;return;
        }
        if(phase==7)
        {
            if(!returnSmokeCaptured && elapsed>.2f)
            {returnSmokeCaptured=true;Capture(wolf,"wolf-return-puff.png");}
            if(elapsed<.85f)return;
            if(wolf.FormName!="Gris")throw new Exception("Grey wolf not revealed after return puff");
            Capture(wolf,"wolf-returned.png");
            Debug.Log("WOLF_PLAYMODE_VERIFIED forms=3 stone=20s heart=15s x2 cursed=exclusive mutant=no_devour");
            SessionState.EraseBool(Key);EditorApplication.update-=Step;
            EditorApplication.isPlaying=false;
            if(Application.isBatchMode)EditorApplication.delayCall+=()=>EditorApplication.Exit(0);
        }
    }
    static void Capture(NewWolfPlayable wolf,string name)
    {
        var camera=wolf.ViewCamera;
        var cameraPosition=camera.transform.position;
        var cameraRotation=camera.transform.rotation;
        bool side=name.Contains("side");
        camera.transform.position=wolf.transform.position+(side?new Vector3(2.8f,1.35f,.5f):new Vector3(1.9f,1.6f,2.2f));
        camera.transform.LookAt(side?(wolf.transform.position+wolf.Target.transform.position)*.5f+Vector3.up*.6f:
            wolf.transform.position+Vector3.up*.6f);
        var rt=new RenderTexture(960,640,24);
        var old=camera.targetTexture;camera.targetTexture=rt;camera.Render();
        RenderTexture.active=rt;
        var tex=new Texture2D(960,640,TextureFormat.RGB24,false);tex.ReadPixels(new Rect(0,0,960,640),0,0);tex.Apply();
        string path=Path.GetFullPath("../../.tmp/"+name);
        File.WriteAllBytes(path,tex.EncodeToPNG());
        camera.targetTexture=old;RenderTexture.active=null;
        camera.transform.SetPositionAndRotation(cameraPosition,cameraRotation);
        UnityEngine.Object.DestroyImmediate(tex);UnityEngine.Object.DestroyImmediate(rt);
        Debug.Log("WOLF_CAPTURE "+path);
    }
    static void CaptureExactImpact(NewWolfPlayable wolf)
    {
        if(wolf.FormName=="Gris" && !exactBiteCaptured)
        {exactBiteCaptured=true;Capture(wolf,"wolf-bite-exact-impact-side.png");}
        if(wolf.FormName=="Maléfique" && !exactDevourCaptured)
        {exactDevourCaptured=true;Capture(wolf,"wolf-devour-exact-impact-side.png");}
    }
}
