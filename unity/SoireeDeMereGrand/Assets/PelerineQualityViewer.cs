using UnityEngine;

public sealed class PelerineQualityViewer : MonoBehaviour
{
    public Camera ViewCamera;
    public Transform Subject;
    public Material CompleteMaterial;
    public Material ColorOnlyMaterial;
    private float yaw=180f,pitch=8f,distance=3.6f;
    private bool colorOnly;

    private void LateUpdate()
    {
        if(ViewCamera==null || Subject==null)return;
        if(Input.GetMouseButton(0) && Input.mousePosition.y<Screen.height-110f)
        {
            yaw+=Input.GetAxis("Mouse X")*3f;
            pitch=Mathf.Clamp(pitch-Input.GetAxis("Mouse Y")*2f,-20f,65f);
        }
        distance=Mathf.Clamp(distance-Input.mouseScrollDelta.y*.2f,1.1f,6f);
        if(Input.GetKeyDown(KeyCode.R)){yaw=180;pitch=8;distance=3.6f;}
        Vector3 target=Subject.position+Vector3.up*.82f;
        ViewCamera.transform.position=target+Quaternion.Euler(pitch,yaw,0)*new Vector3(0,0,-distance);
        ViewCamera.transform.LookAt(target);
    }

    private void OnGUI()
    {
        GUI.Box(new Rect(12,12,570,96),"PÈLERINE — VALIDATION GRAPHIQUE 1");
        GUI.Label(new Rect(24,38,550,22),"Textures originales 4096 × 4096 · sans compression · modèle non réduit");
        if(GUI.Button(new Rect(24,68,260,28),colorOnly?"Afficher les matériaux complets":"Afficher la couleur sans éclairage"))
        {
            colorOnly=!colorOnly;
            foreach(Renderer part in Subject.GetComponentsInChildren<Renderer>())
                part.sharedMaterial=colorOnly?ColorOnlyMaterial:CompleteMaterial;
        }
        GUI.Label(new Rect(298,73,270,22),"Glisser : tourner · Molette : zoom · R : retour");
    }
}
