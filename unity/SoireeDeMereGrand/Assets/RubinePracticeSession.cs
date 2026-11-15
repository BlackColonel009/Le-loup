using System.Collections;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.UIElements;

// Keeps the existing lobby alive during a local movement trial.
public sealed class RubinePracticeSession : MonoBehaviour
{
    public const string ScenePath="Assets/Refonte/Essai_Rubine_Jouable.unity";
    public const string MapScenePath="Assets/Refonte/ClairiereMap/Clairiere_Exterieur_2D.unity";
    private static RubinePracticeSession current;
    private MereGrandHome home;
    private Camera[] cameras;
    private AudioListener[] listeners;
    private Scene previous;
    private Scene mapScene;
    private bool busy;
    public static void Open(MereGrandHome owner)
    {
        if(current!=null)return;
        if(!Application.CanStreamedLevelBeLoaded(ScenePath))
        {Debug.LogError("Créer la scène avec Mère-grand > Jouer > Essai Rubine.");return;}
        if(!Application.CanStreamedLevelBeLoaded(MapScenePath))
        {Debug.LogError("Clairière 2D absente des scènes de build.");return;}
        current=owner.gameObject.AddComponent<RubinePracticeSession>();
        current.home=owner;current.StartCoroutine(current.Enter());
    }
    private IEnumerator Enter()
    {
        busy=true;previous=SceneManager.GetActiveScene();
        cameras=System.Array.FindAll(FindObjectsByType<Camera>(FindObjectsSortMode.None),c=>c.enabled);
        listeners=System.Array.FindAll(FindObjectsByType<AudioListener>(FindObjectsSortMode.None),a=>a.enabled);
        home.GetComponent<UIDocument>().rootVisualElement.style.display=DisplayStyle.None;
        foreach(var c in cameras)c.enabled=false;
        foreach(var a in listeners)a.enabled=false;
        yield return SceneManager.LoadSceneAsync(ScenePath,LoadSceneMode.Additive);
        var practice=SceneManager.GetSceneByPath(ScenePath);
        yield return SceneManager.LoadSceneAsync(MapScenePath,LoadSceneMode.Additive);
        mapScene=SceneManager.GetSceneByPath(MapScenePath);
        ClairierePracticeBridge.Connect(practice,mapScene);
        SceneManager.SetActiveScene(SceneManager.GetSceneByPath(ScenePath));busy=false;
    }
    public static void Return()
    {
        if(current!=null){if(!current.busy)current.StartCoroutine(current.Leave());}
        else if(Application.CanStreamedLevelBeLoaded("Assets/QualityReview/Interface/Accueil_MereGrand.unity"))
            SceneManager.LoadScene("Assets/QualityReview/Interface/Accueil_MereGrand.unity");
    }
    private IEnumerator Leave()
    {
        busy=true;SceneManager.SetActiveScene(previous);
        if(mapScene.IsValid() && mapScene.isLoaded)yield return SceneManager.UnloadSceneAsync(mapScene);
        yield return SceneManager.UnloadSceneAsync(ScenePath);
        foreach(var c in cameras)if(c)c.enabled=true;
        foreach(var a in listeners)if(a)a.enabled=true;
        if(home)home.GetComponent<UIDocument>().rootVisualElement.style.display=DisplayStyle.Flex;
        current=null;Destroy(this);
    }
    private void OnDestroy(){if(current==this)current=null;}
}
