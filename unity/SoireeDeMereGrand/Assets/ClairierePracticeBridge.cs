using UnityEngine;
using UnityEngine.SceneManagement;

// Joins the approved exterior to the existing playable Rubine without changing
// the source character scene or the landscape scene.
public static class ClairierePracticeBridge
{
    public static void Connect(Scene practice,Scene map)
    {
        RubineLocomotionMotor motor=null;
        RubineLocomotionInput input=null;
        Camera playerCamera=null;
        foreach(var root in practice.GetRootGameObjects())
        {
            if(!motor)motor=root.GetComponentInChildren<RubineLocomotionMotor>(true);
            if(!input)input=root.GetComponentInChildren<RubineLocomotionInput>(true);
        }
        if(!motor || !input)throw new System.Exception("Rubine ou son interface manque dans l'essai.");
        playerCamera=input.ViewCamera?input.ViewCamera:motor.ViewCamera;
        if(!playerCamera)throw new System.Exception("Caméra de Rubine absente.");
        foreach(var root in practice.GetRootGameObjects())
        {
            bool needed=root==motor.transform.root.gameObject ||
                root==input.transform.root.gameObject || root==playerCamera.transform.root.gameObject;
            if(!needed)root.SetActive(false);
        }
        foreach(var root in map.GetRootGameObjects())
        {
            foreach(var camera in root.GetComponentsInChildren<Camera>(true))camera.enabled=false;
            foreach(var listener in root.GetComponentsInChildren<AudioListener>(true))listener.enabled=false;
        }
        var body=motor.GetComponent<CharacterController>();
        if(body)body.enabled=false;
        motor.transform.position=new Vector3(52,.2f,-6);
        motor.transform.rotation=Quaternion.Euler(0,0,0);
        motor.AnalogInput=Vector2.zero;
        if(body)body.enabled=true;
        input.CameraOffset=new Vector3(5.3f,7.2f,-8.4f);
        input.RefreshCamera();
        input.gameObject.AddComponent<ClairiereMiniMap>().Initialize(motor,map);
        playerCamera.enabled=true;
        var listener=playerCamera.GetComponent<AudioListener>();if(listener)listener.enabled=true;
        Debug.Log("CLAIRIERE_PRACTICE_READY Rubine="+motor.transform.position+" map="+map.path+
            " hud="+(motor.GetComponent<NewCharacterHud>()!=null));
    }
}
