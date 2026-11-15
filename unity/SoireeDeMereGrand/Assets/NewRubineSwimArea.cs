using UnityEngine;

// The neutral pool marks where swimming replaces ground locomotion in the playable review.
public sealed class NewRubineSwimArea : MonoBehaviour
{
    public RubineLocomotionMotor Motor;
    public Vector2 HalfSize=new Vector2(1.6f,1.4f);
    public float SurfaceY=.13f;
    public bool Inside { get; private set; }

    private void Update()
    {
        if(Motor==null)return;
        Vector3 local=transform.InverseTransformPoint(Motor.transform.position);
        bool inside=Mathf.Abs(local.x)<HalfSize.x-.15f && Mathf.Abs(local.z)<HalfSize.y-.15f;
        if(inside==Inside)return;
        Inside=inside;
        Motor.Swimming=inside;
        Motor.SwimRootY=.02f;
        Debug.Log("RUBINE_SWIM_AREA "+(inside?"ENTER":"EXIT"));
    }

    private void OnDisable()
    {
        if(Motor!=null)Motor.Swimming=false;
        Inside=false;
    }
}
