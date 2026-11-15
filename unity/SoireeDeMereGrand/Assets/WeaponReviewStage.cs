using UnityEngine;

[DefaultExecutionOrder(2000)]
public sealed class WeaponReviewStage : MonoBehaviour
{
    public DomainePrototype Domaine;
    private float yaw=90,pitch=12,distance=8.5f;
    private void Start(){Domaine.BeginWeaponQualityReview();}
    private void Update(){Domaine.KeepWeaponQualityReviewReady();if(Input.GetKeyDown(KeyCode.R))Domaine.BeginWeaponQualityReview();}
    private void LateUpdate()
    {
        if(Input.GetMouseButton(1)){yaw+=Input.GetAxis("Mouse X")*3;pitch=Mathf.Clamp(pitch-Input.GetAxis("Mouse Y")*2,-10,65);}
        distance=Mathf.Clamp(distance-Input.mouseScrollDelta.y*.3f,2,15);
        Camera camera=Domaine.WeaponReviewCamera;Vector3 target=Domaine.WeaponReviewCenter();
        camera.transform.position=target+Quaternion.Euler(pitch,yaw,0)*new Vector3(0,0,-distance);camera.transform.LookAt(target);
    }
    private void OnGUI()
    {
        GUI.Box(new Rect(12,12,710,76),"VALIDATION · CANNE ET MARTEAU · MODÈLES ET TEXTURES D’ORIGINE");
        GUI.Label(new Rect(24,40,690,22),"G : lancer / fusée · F répété : combo marteau · Y : attraper · R : réinitialiser");
        GUI.Label(new Rect(24,62,690,22),"Cible d’essai régénérée · Clic droit : tourner la caméra · Molette : zoom");
    }
}
