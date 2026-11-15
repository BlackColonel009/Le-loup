using System;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.UIElements;

public static class PlayerActionControlReview
{
    const string FruitKey="FruitActionControlReview",WolfKey="WolfActionControlReview";
    static int stage;
    static double since;
    static RubineLocomotionMotor rubine;
    static RubinePickupCollector collector;
    static RubinePickupFruit fruit;
    static NewWolfPlayable wolf;
    static Vector3 initialPosition,initialForward;
    static int initialHearts;

    public static void VerifyFruit()
    {
        EditorSceneManager.OpenScene("Assets/Refonte/Essai_Rubine_Jouable.unity");
        SessionState.SetBool(FruitKey,true);EditorApplication.update+=CheckFruit;
        EditorApplication.isPlaying=true;
    }
    public static void VerifyWolf()
    {
        EditorSceneManager.OpenScene("Assets/Refonte/Essai_Loups_Jouable.unity");
        SessionState.SetBool(WolfKey,true);EditorApplication.update+=CheckWolf;
        EditorApplication.isPlaying=true;
    }
    [InitializeOnLoadMethod] static void Resume()
    {
        if(SessionState.GetBool(FruitKey,false))EditorApplication.update+=CheckFruit;
        if(SessionState.GetBool(WolfKey,false))EditorApplication.update+=CheckWolf;
    }

    static void CheckFruit()
    {
        if(!SessionState.GetBool(FruitKey,false) || !EditorApplication.isPlaying ||
           EditorApplication.isCompiling || Time.frameCount<8)return;
        if(stage==0)
        {
            rubine=UnityEngine.Object.FindFirstObjectByType<RubineLocomotionMotor>();
            collector=rubine.GetComponent<RubinePickupCollector>();
            fruit=UnityEngine.Object.FindFirstObjectByType<RubinePickupFruit>();
            if(!collector || !fruit)throw new Exception("Collecteur ou fruit absent");
            var body=rubine.GetComponent<CharacterController>();body.enabled=false;
            rubine.transform.position=fruit.transform.position+Vector3.forward*.65f;
            body.enabled=true;initialPosition=fruit.transform.position;
            if(!collector.CanCollect)throw new Exception("Bouton Ramasser ne devient pas disponible à proximité");
            stage=1;since=EditorApplication.timeSinceStartup;return;
        }
        if(stage==1 && EditorApplication.timeSinceStartup-since>.6)
        {
            var controls=UnityEngine.Object.FindFirstObjectByType<RubineLocomotionInput>();
            Button collectButton=null;
            foreach(var button in controls.GetComponent<UIDocument>().rootVisualElement.Query<Button>().ToList())
                if(button.text=="Ramasser"){collectButton=button;break;}
            if(collectButton==null || collectButton.style.display.value!=DisplayStyle.Flex)
                throw new Exception("Bouton Ramasser masqué malgré le fruit proche");
            if(collector.Started!=0 || fruit.Collected || fruit.Claimed ||
               Vector3.Distance(initialPosition,fruit.transform.position)>.001f)
                throw new Exception("Le fruit a bougé sans commande du joueur");
            if(!collector.TryCollectNearest() || collector.Started!=1 || !collector.IsCollecting)
                throw new Exception("Le bouton Ramasser n'a pas déclenché la cueillette");
            Debug.Log("FRUIT_ACTION_VERIFIED immobile à proximité puis cueillette sur appui");
            Finish(FruitKey,CheckFruit);
        }
    }

    static void CheckWolf()
    {
        if(!SessionState.GetBool(WolfKey,false) || !EditorApplication.isPlaying ||
           EditorApplication.isCompiling || Time.frameCount<8)return;
        if(stage==0)
        {
            wolf=UnityEngine.Object.FindFirstObjectByType<NewWolfPlayable>();
            if(!wolf || !wolf.Target || wolf.Session==null)throw new Exception("Loup de contrôle absent");
            initialPosition=wolf.transform.position;initialForward=wolf.transform.forward;
            wolf.Target.transform.position=initialPosition-initialForward*2f;
            initialHearts=wolf.Target.Hearts;
            if(!wolf.RequestAttack())throw new Exception("Attaque de base refusée sans cible devant");
            stage=1;since=EditorApplication.timeSinceStartup;return;
        }
        if(stage==1 && EditorApplication.timeSinceStartup-since>.55)
        {
            var delta=wolf.transform.position-initialPosition;
            if(Vector3.Dot(wolf.transform.forward,initialForward)<.98f ||
               Vector3.Dot(delta,initialForward)<0 || wolf.Target.Hearts!=initialHearts)
                throw new Exception("Le loup a suivi Rubine derrière lui ou a touché sans contact");
            Debug.Log("WOLF_ACTION_VERIFIED attaque en avant sans poursuite de Rubine");
            wolf.Session.BeginNight();
            wolf.Session.Collect(wolf.PlayerId,NewBoostKind.CursedArm,Time.time);
            if(!wolf.ActivateCurse())throw new Exception("Transformation du loup maléfique impossible");
            stage=2;since=EditorApplication.timeSinceStartup;
        }
        if(stage==2 && wolf.FormName=="Maléfique" &&
           EditorApplication.timeSinceStartup-since>2)
        {
            wolf.Target.transform.position=wolf.transform.position+wolf.transform.right*2f;
            initialPosition=wolf.transform.position;initialForward=wolf.transform.forward;
            initialHearts=wolf.Target.Hearts;
            if(!wolf.RequestAttack())return;
            wolf.RequestAttack(); // Double appui explicite : enchaîne avec Swiping.
            stage=3;since=EditorApplication.timeSinceStartup;
        }
        if(stage==3 && EditorApplication.timeSinceStartup-since>.55)
        {
            if(Vector3.Distance(initialPosition,wolf.transform.position)>.12f ||
               Vector3.Dot(initialForward,wolf.transform.forward)<.98f ||
               wolf.Target.Hearts!=initialHearts)
                throw new Exception("Le poing du loup maléfique a poursuivi la cible latérale");
            stage=4;since=EditorApplication.timeSinceStartup;
        }
        if(stage==4 && wolf.MutantAttacking && wolf.MutantAttackKind==2)
        {
            if(Vector3.Distance(initialPosition,wolf.transform.position)>.12f ||
               Vector3.Dot(initialForward,wolf.transform.forward)<.98f)
                throw new Exception("Le balayage du loup maléfique s'est dirigé vers Rubine");
            stage=5;since=EditorApplication.timeSinceStartup;
        }
        if(stage==5 && !wolf.MutantAttacking && EditorApplication.timeSinceStartup-since>1.5)
        {
            initialPosition=wolf.transform.position;initialForward=wolf.transform.forward;
            wolf.Target.transform.position=wolf.transform.position-wolf.transform.forward*4f;
            if(!wolf.RequestJumpAttack())return;
            stage=6;since=EditorApplication.timeSinceStartup;
        }
        if(stage==6 && EditorApplication.timeSinceStartup-since>1.6)
        {
            Vector3 delta=wolf.transform.position-initialPosition;
            float forward=Vector3.Dot(delta,initialForward);
            if(forward<1.8f || (delta-initialForward*forward).magnitude>.35f ||
               Vector3.Dot(wolf.transform.forward,initialForward)<.98f)
                throw new Exception("Saut lourd dirigé vers Rubine au lieu de l'avant");
            Debug.Log("MUTANT_ACTIONS_VERIFIED poing, balayage et saut lourd sans poursuite ciblée");
            Finish(WolfKey,CheckWolf);
        }
        if(stage>=2 && EditorApplication.timeSinceStartup-since>10)
            throw new Exception("Séquence du loup maléfique incomplète à l'étape "+stage);
    }
    static void Finish(string key,EditorApplication.CallbackFunction callback)
    {
        SessionState.SetBool(key,false);EditorApplication.update-=callback;
        EditorApplication.isPlaying=false;
        if(Application.isBatchMode)EditorApplication.Exit(0);
    }
}
