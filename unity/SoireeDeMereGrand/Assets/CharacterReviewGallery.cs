using UnityEngine;

public sealed class CharacterReviewGallery : MonoBehaviour
{
    public GameObject[] Characters;
    public Camera ViewCamera;
    private readonly string[] labels={"Rubine · 8K","Pèlerine · 4K","Loup · 4K","Alpha · 4K"};
    private int selected=-1;
    private float yaw=180,pitch=7,distance=9;
    private Vector3 target=new Vector3(0,.75f,0);
    private void LateUpdate()
    {
        if(Input.GetMouseButton(0) && Input.mousePosition.y<Screen.height-100){yaw+=Input.GetAxis("Mouse X")*3;pitch=Mathf.Clamp(pitch-Input.GetAxis("Mouse Y")*2,-15,60);}
        distance=Mathf.Clamp(distance-Input.mouseScrollDelta.y*.25f,1.2f,12);
        ViewCamera.transform.position=target+Quaternion.Euler(pitch,yaw,0)*new Vector3(0,0,-distance);
        ViewCamera.transform.LookAt(target);
    }
    private void Select(int index)
    {
        selected=index;yaw=180;pitch=7;
        for(int i=0;i<Characters.Length;i++)Characters[i].SetActive(index<0 || index==i);
        if(index<0){target=new Vector3(0,.75f,0);distance=9;return;}
        Renderer[] renderers=Characters[index].GetComponentsInChildren<Renderer>();
        Bounds bounds=renderers[0].bounds;foreach(Renderer part in renderers)bounds.Encapsulate(part.bounds);
        target=bounds.center;distance=Mathf.Max(2f,bounds.size.magnitude*1.4f);
    }
    private void OnGUI()
    {
        GUI.Box(new Rect(12,12,730,85),"PERSONNAGES · TEXTURES ORIGINALES SANS COMPRESSION");
        if(GUI.Button(new Rect(24,42,100,28),"Tous"))Select(-1);
        for(int i=0;i<Characters.Length;i++)if(GUI.Button(new Rect(132+i*147,42,140,28),labels[i]))Select(i);
        GUI.Label(new Rect(24,74,700,22),"Clic gauche : tourner · Molette : zoom · Modèles et animations conservés");
    }
}
