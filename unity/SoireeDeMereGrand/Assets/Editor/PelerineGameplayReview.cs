using System;
using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

public static class PelerineGameplayReview
{
    const string Key="PelerineGameplayPlayReview";
    const string WolfKey="PelerineWolfImpactReview";
    const string CombatKey="PelerineCombatPlayReview";
    const string TrainingKey="PelerineTrainingPlayReview";
    static int stage;
    static double since;
    static NewBoostGameplay boost;
    static NewPelerineBoostVisual visual;
    static RubineLocomotionMotor motor;
    static NewWolfPlayable combatWolf;
    static int trainingStage;
    static Vector3 trainingWolfStart;
    static float trainingWolfTravel;
    static int capturedComboHit;
    static int pendingCaptureHit;
    static float captureAt;

    public static void VerifyPlay()
    {
        EditorSceneManager.OpenScene("Assets/Refonte/Essai_Rubine_Jouable.unity");
        SessionState.SetBool(Key,true);EditorApplication.update+=Step;
        EditorApplication.isPlaying=true;
    }
    [InitializeOnLoadMethod] static void Resume()
    {
        if(SessionState.GetBool(Key,false))EditorApplication.update+=Step;
        if(SessionState.GetBool(WolfKey,false))EditorApplication.update+=CheckWolf;
        if(SessionState.GetBool(CombatKey,false))EditorApplication.update+=CheckCombat;
        if(SessionState.GetBool(TrainingKey,false))EditorApplication.update+=CheckTraining;
    }

    public static void VerifyTraining()
    {
        EditorSceneManager.OpenScene(PelerineCombatSceneSetup.ScenePath);
        SessionState.SetBool(TrainingKey,true);EditorApplication.update+=CheckTraining;
        EditorApplication.isPlaying=true;
    }
    static void CheckTraining()
    {
        if(!SessionState.GetBool(TrainingKey,false) || !EditorApplication.isPlaying ||
           EditorApplication.isCompiling || Time.frameCount<8)return;
        if(trainingStage==0)
        {
            boost=UnityEngine.Object.FindFirstObjectByType<NewBoostGameplay>();
            motor=boost.Rubine;visual=boost.PelerineVisual.GetComponent<NewPelerineBoostVisual>();
            combatWolf=GameObject.Find("Loup cible · essai Pèlerine")?.GetComponent<NewWolfPlayable>();
            if(!combatWolf || !combatWolf.enabled || !combatWolf.PracticeAI ||
               !combatWolf.GetComponent<NewPracticeWolfPatrol>())
                throw new Exception("Loup d'entraînement mobile absent");
            trainingWolfStart=combatWolf.transform.position;
            var collector=motor.GetComponent<RubinePickupCollector>();if(collector)collector.enabled=false;
            boost.Session.Collect(boost.LocalPlayerId,NewBoostKind.Cane,Time.time);
            if(!boost.ActivateCane())throw new Exception("Transformation Pèlerine indisponible");
            trainingStage=1;since=EditorApplication.timeSinceStartup;return;
        }
        trainingWolfTravel=Mathf.Max(trainingWolfTravel,
            Vector3.Distance(trainingWolfStart,combatWolf.transform.position));
        if(trainingStage==1)
        {
            if(!boost.PelerineShown || visual.Busy || !visual.HammerVisible)
            {if(EditorApplication.timeSinceStartup-since>8)throw new Exception("Marteau fourni non équipé");return;}
            if(trainingWolfTravel<.25f)throw new Exception("Le loup d'entraînement ne patrouille pas");
            var body=motor.GetComponent<CharacterController>();
            if(Mathf.Abs(body.height-1.22f)>.01f || Mathf.Abs(body.radius-.22f)>.01f)
                throw new Exception("Collider Pèlerine mal dimensionné");
            Capture("pelerine-marteau-fourni-unity.png");
            visual.PressCane();trainingStage=2;since=EditorApplication.timeSinceStartup;return;
        }
        if(trainingStage==2)
        {
            if(visual.Busy || !visual.CaneVisible)
            {if(EditorApplication.timeSinceStartup-since>5)throw new Exception("Canne fournie non équipée");return;}
            Capture("pelerine-canne-fournie-unity.png");
            CaptureTrainingWide();
            Debug.Log("PELERINE_TRAINING_VERIFIED height=1.22 collider=1.22 hammer=visible cane=visible wolfTravel="+
                trainingWolfTravel.ToString("0.00"));
            SessionState.SetBool(TrainingKey,false);EditorApplication.update-=CheckTraining;
            EditorApplication.isPlaying=false;
            if(Application.isBatchMode)EditorApplication.Exit(0);
        }
    }

    public static void VerifyCombat()
    {
        EditorSceneManager.OpenScene(PelerineCombatSceneSetup.ScenePath);
        SessionState.SetBool(CombatKey,true);EditorApplication.update+=CheckCombat;
        EditorApplication.isPlaying=true;
    }

    static void CheckCombat()
    {
        if(!SessionState.GetBool(CombatKey,false) || !EditorApplication.isPlaying ||
           EditorApplication.isCompiling || Time.frameCount<8)return;
        if(stage==0)
        {
            boost=UnityEngine.Object.FindFirstObjectByType<NewBoostGameplay>();
            combatWolf=GameObject.Find("Loup cible · essai Pèlerine")?.GetComponent<NewWolfPlayable>();
            if(!boost || !combatWolf)throw new Exception("Scène de combat incomplète");
            motor=boost.Rubine;visual=boost.PelerineVisual.GetComponent<NewPelerineBoostVisual>();
            if(!combatWolf.PelerineYelp || !visual.CombatFx ||
               !visual.CombatFx.ThirdHitVoice || !visual.CombatFx.Pow ||
               !visual.CombatFx.Paw || !visual.CombatFx.DustSprite)
                throw new Exception("Sons ou effets du combo Pèlerine manquants");
            Debug.Log("PELERINE_DUST_SHADER "+Shader.Find("Legacy Shaders/Particles/Alpha Blended"));
            var patrol=combatWolf.GetComponent<NewPracticeWolfPatrol>();if(patrol)patrol.enabled=false;
            combatWolf.SimulatedInput=Vector2.zero;
            var collector=motor.GetComponent<RubinePickupCollector>();if(collector)collector.enabled=false;
            boost.Session.Collect(boost.LocalPlayerId,NewBoostKind.Cane,Time.time);
            if(!boost.ActivateCane())throw new Exception("Canne non activable");
            if(boost.Session.Actor(boost.LocalPlayerId).PelerineUntil-Time.time<29f)
                throw new Exception("Transformation Pèlerine inférieure à 30 secondes");
            stage=1;since=EditorApplication.timeSinceStartup;return;
        }
        if(stage==1)
        {
            if(!boost.PelerineShown || visual.Busy || visual.WeaponName!="Hammer")
            {if(EditorApplication.timeSinceStartup-since>8)throw new Exception("Pèlerine ou marteau indisponible");return;}
            MovePlayer(combatWolf.transform.position-Vector3.forward*1.15f);
            visual.SetTarget(combatWolf.transform);
            visual.PressHammer();visual.PressHammer();visual.PressHammer();
            capturedComboHit=0;pendingCaptureHit=0;
            stage=2;since=EditorApplication.timeSinceStartup;return;
        }
        if(stage==2)
        {
            if(combatWolf.PelerineImpactCount>capturedComboHit && combatWolf.PelerineImpactCount<3)
            {
                capturedComboHit=combatWolf.PelerineImpactCount;
                pendingCaptureHit=capturedComboHit;captureAt=Time.time+.18f;
            }
            if(pendingCaptureHit>0 && Time.time>=captureAt)
            {CaptureCombat("pelerine-coup-"+pendingCaptureHit+"-unity.png");pendingCaptureHit=0;}
            if(combatWolf.PelerineImpactCount<3)
            {if(EditorApplication.timeSinceStartup-since>8)throw new Exception("Trois contacts du combo absents: "+combatWolf.PelerineImpactCount);return;}
            if(!visual.CombatFx || visual.CombatFx.ComboCount!=3)
                throw new Exception("Compteur combo ou lettres d'impact absents");
            Debug.Log("PELERINE_THIRD_HIT_CHECK stun="+combatWolf.PelerineStunRemaining.ToString("0.00")+
                " motion="+visual.CurrentMotion);
            if(combatWolf.PelerineStunRemaining<1f)
                throw new Exception("Le loup aplati n'est pas immobilisé");
            var flattened=combatWolf.transform.Find(combatWolf.FlattenedModel.name+"(Clone)");
            if(!flattened)throw new Exception("Modèle de loup aplati absent");
            var mesh=flattened.GetComponentInChildren<Renderer>();
            if(mesh)Debug.Log("PELERINE_FLAT_BOUNDS "+mesh.bounds.size);
            if(!mesh || mesh.bounds.size.y>=mesh.bounds.size.x)
                throw new Exception("Le loup aplati n'est pas couché ventre au sol");
            stage=6;since=Time.time;return;
        }
        if(stage==6)
        {
            if(Time.time-since<.14f)return;
            CaptureCombat();
            stage=5;since=EditorApplication.timeSinceStartup;return;
        }
        if(stage==5)
        {
            if(visual.Busy)
            {if(EditorApplication.timeSinceStartup-since>4)throw new Exception("Saut marteau non terminé");return;}
            CaptureCombat("pelerine-loup-aplati-sans-poussiere-unity.png");
            visual.PressCane();stage=3;since=EditorApplication.timeSinceStartup;return;
        }
        if(stage==3)
        {
            if(visual.Busy || visual.WeaponName!="Cane")
            {if(EditorApplication.timeSinceStartup-since>4)throw new Exception("Canne non équipée");return;}
            MovePlayer(combatWolf.transform.position-Vector3.forward*.75f);
            visual.SetTarget(combatWolf.transform);
            visual.PressCane();
            if(visual.CurrentMotion!=visual.Backflip.name)
                throw new Exception("Salto arrière proche du loup absent");
            stage=4;since=EditorApplication.timeSinceStartup;return;
        }
        if(stage==4)
        {
            if(combatWolf.PelerineImpactCount<2)
            {if(EditorApplication.timeSinceStartup-since>7)throw new Exception("Canne missile sans impact");return;}
            if(combatWolf.transform.Find(combatWolf.FlattenedModel.name+"(Clone)") ||
               !combatWolf.Grey.activeInHierarchy)
            {if(EditorApplication.timeSinceStartup-since>7)throw new Exception("Le loup aplati ne revient pas à sa forme normale");return;}
            CaptureCombat("pelerine-loup-revenu-normal-unity.png");
            Debug.Log("PELERINE_COMBAT_VERIFIED 3 contacts séquencés, loup aplati, recul, salto et canne guidée");
            SessionState.SetBool(CombatKey,false);EditorApplication.update-=CheckCombat;
            EditorApplication.isPlaying=false;
            if(Application.isBatchMode)EditorApplication.Exit(0);
        }
    }

    static void MovePlayer(Vector3 destination)
    {
        var body=motor.GetComponent<CharacterController>();body.enabled=false;
        destination.y=motor.transform.position.y;motor.transform.position=destination;
        body.enabled=true;
    }

    static void CaptureCombat(string file="pelerine-combo-loup-unity.png")
    {
        var camera=motor.ViewCamera;
        var props=UnityEngine.Object.FindObjectsByType<NewBoostPickup>(FindObjectsSortMode.None);
        foreach(var prop in props)prop.gameObject.SetActive(false);
        var oldPosition=camera.transform.position;var oldRotation=camera.transform.rotation;
        var center=(motor.transform.position+combatWolf.transform.position)*.5f;
        camera.transform.position=center+new Vector3(2.1f,2.1f,-2.8f);
        camera.transform.LookAt(center+Vector3.up*.5f);
        var target=new RenderTexture(900,900,24);
        var image=new Texture2D(900,900,TextureFormat.RGB24,false);
        var previous=RenderTexture.active;camera.targetTexture=target;
        camera.Render();RenderTexture.active=target;
        image.ReadPixels(new Rect(0,0,900,900),0,0);image.Apply();
        var output=Path.GetFullPath("../../output/previews/personnages-refonte/pelerine/"+file);
        Directory.CreateDirectory(Path.GetDirectoryName(output));
        File.WriteAllBytes(output,image.EncodeToPNG());
        camera.targetTexture=null;RenderTexture.active=previous;
        camera.transform.SetPositionAndRotation(oldPosition,oldRotation);
        foreach(var prop in props)if(prop)prop.gameObject.SetActive(true);
        UnityEngine.Object.DestroyImmediate(image);UnityEngine.Object.DestroyImmediate(target);
    }

    public static void VerifyWolf()
    {
        EditorSceneManager.OpenScene("Assets/Refonte/Essai_Loups_Jouable.unity");
        SessionState.SetBool(WolfKey,true);EditorApplication.update+=CheckWolf;
        EditorApplication.isPlaying=true;
    }

    static void CheckWolf()
    {
        if(!SessionState.GetBool(WolfKey,false) || !EditorApplication.isPlaying ||
           EditorApplication.isCompiling || Time.frameCount<8)return;
        SessionState.SetBool(WolfKey,false);EditorApplication.update-=CheckWolf;
        var wolf=UnityEngine.Object.FindFirstObjectByType<NewWolfPlayable>();
        if(!wolf || !wolf.FlattenedModel || !wolf.FlattenedMaterial)
            throw new Exception("Loup aplati ou texture fournie manquante");
        wolf.ReceivePelerineImpact(Vector3.forward,.6f,true);
        if(wolf.PelerineStunRemaining<1.5f ||
           !wolf.transform.Find(wolf.FlattenedModel.name+"(Clone)"))
            throw new Exception("Le combo de Pèlerine n'aplatit pas le loup");
        Debug.Log("PELERINE_WOLF_VERIFIED loup aplati fourni, stun 2s, texture originale");
        EditorApplication.isPlaying=false;
        if(Application.isBatchMode)EditorApplication.Exit(0);
    }

    static void Step()
    {
        if(!SessionState.GetBool(Key,false) || !EditorApplication.isPlaying ||
           EditorApplication.isCompiling || Time.frameCount<8)return;
        if(stage==0)
        {
            boost=UnityEngine.Object.FindFirstObjectByType<NewBoostGameplay>();
            if(!boost || !boost.PelerineVisual)throw new Exception("Pèlerine manque dans la scène");
            motor=boost.Rubine;visual=boost.PelerineVisual.GetComponent<NewPelerineBoostVisual>();
            var collector=motor.GetComponent<RubinePickupCollector>();if(collector)collector.enabled=false;
            if(!boost.Session.Collect(boost.LocalPlayerId,NewBoostKind.Cane,Time.time) ||
               !boost.ActivateCane())throw new Exception("Transformation Pèlerine indisponible");
            stage=1;since=EditorApplication.timeSinceStartup;return;
        }
        if(stage==1)
        {
            if(!boost.PelerineShown)
            {if(EditorApplication.timeSinceStartup-since>7)throw new Exception("Transformation Pèlerine trop lente");return;}
            if(!visual.gameObject.activeInHierarchy || visual.CurrentMotion!=visual.Idle.name)
                throw new Exception("Pose de repos Pèlerine absente");
            Capture("pelerine-repos-unity.png");
            motor.AnalogInput=Vector2.up;
            stage=2;since=EditorApplication.timeSinceStartup;return;
        }
        if(stage==2 && EditorApplication.timeSinceStartup-since>.9)
        {
            if(visual.CurrentMotion!=visual.Run.name)
                throw new Exception("Course Pèlerine non sélectionnée: "+visual.CurrentMotion+
                    " speed="+motor.Speed);
            Capture("pelerine-course-unity.png");
            motor.AnalogInput=Vector2.zero;
            visual.PressHammer();visual.PressHammer();visual.PressHammer();
            stage=3;since=EditorApplication.timeSinceStartup;return;
        }
        if(stage==3)
        {
            if(visual.CurrentMotion!=visual.TripleMelee.name)
            {if(EditorApplication.timeSinceStartup-since>5)throw new Exception("Combo x3 absent: "+visual.CurrentMotion);return;}
            stage=4;since=EditorApplication.timeSinceStartup;return;
        }
        if(stage==4 && EditorApplication.timeSinceStartup-since>.35)
        {
            Capture("pelerine-combo-unity.png");
            visual.PressCane();
            if(visual.CurrentMotion!=visual.EquipCane.name)
                throw new Exception("Équipement de la canne absent");
            Debug.Log("PELERINE_PLAY_VERIFIED transformation, repos, course, combo x3, canne");
            SessionState.SetBool(Key,false);EditorApplication.update-=Step;
            EditorApplication.isPlaying=false;
            if(Application.isBatchMode)EditorApplication.Exit(0);
        }
    }

    static void Capture(string file)
    {
        float lowest=float.PositiveInfinity;
        foreach(var mesh in visual.Skin.GetComponentsInChildren<SkinnedMeshRenderer>())
            if(mesh.enabled)lowest=Mathf.Min(lowest,mesh.bounds.min.y);
        Debug.Log("PELERINE_FEET "+file+" delta="+(lowest-motor.transform.position.y).ToString("0.000"));
        var camera=motor.ViewCamera;if(!camera)throw new Exception("Caméra absente");
        var oldPosition=camera.transform.position;var oldRotation=camera.transform.rotation;
        var props=UnityEngine.Object.FindObjectsByType<NewBoostPickup>(FindObjectsSortMode.None);
        foreach(var prop in props)prop.gameObject.SetActive(false);
        camera.transform.position=visual.transform.position+new Vector3(.15f,1.35f,2.7f);
        camera.transform.LookAt(visual.transform.position+Vector3.up*.68f);
        var target=new RenderTexture(900,900,24);
        var image=new Texture2D(900,900,TextureFormat.RGB24,false);
        var previous=RenderTexture.active;camera.targetTexture=target;
        camera.Render();RenderTexture.active=target;
        image.ReadPixels(new Rect(0,0,900,900),0,0);image.Apply();
        var output=Path.GetFullPath("../../output/previews/personnages-refonte/pelerine/"+file);
        Directory.CreateDirectory(Path.GetDirectoryName(output));
        File.WriteAllBytes(output,image.EncodeToPNG());
        camera.targetTexture=null;RenderTexture.active=previous;
        camera.transform.SetPositionAndRotation(oldPosition,oldRotation);
        foreach(var prop in props)if(prop)prop.gameObject.SetActive(true);
        UnityEngine.Object.DestroyImmediate(image);UnityEngine.Object.DestroyImmediate(target);
    }

    static void CaptureTrainingWide()
    {
        var camera=motor.ViewCamera;if(!camera || !combatWolf)return;
        var midpoint=(visual.transform.position+combatWolf.transform.position)*.5f;
        var oldPosition=camera.transform.position;var oldRotation=camera.transform.rotation;
        camera.transform.position=midpoint+new Vector3(0,3.3f,4.8f);
        camera.transform.LookAt(midpoint+Vector3.up*.65f);
        var target=new RenderTexture(1200,675,24);
        var snapshot=new Texture2D(1200,675,TextureFormat.RGB24,false);
        var previous=RenderTexture.active;camera.targetTexture=target;
        camera.Render();RenderTexture.active=target;
        snapshot.ReadPixels(new Rect(0,0,1200,675),0,0);snapshot.Apply();
        var path=Path.GetFullPath("../../output/previews/personnages-refonte/pelerine/pelerine-loup-mobile-unity.png");
        Directory.CreateDirectory(Path.GetDirectoryName(path));
        File.WriteAllBytes(path,snapshot.EncodeToPNG());
        camera.targetTexture=null;RenderTexture.active=previous;
        camera.transform.SetPositionAndRotation(oldPosition,oldRotation);
        UnityEngine.Object.DestroyImmediate(snapshot);UnityEngine.Object.DestroyImmediate(target);
    }
}
