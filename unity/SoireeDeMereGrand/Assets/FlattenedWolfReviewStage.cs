using UnityEngine;

/// <summary>Preview of the supplied static impact model, before combat integration.</summary>
public sealed class FlattenedWolfReviewStage : MonoBehaviour
{
    public GameObject Standing;
    public GameObject Flattened;
    public Camera ViewCamera;
    private float started;
    private float yaw = 30f;
    private float pitch = 28f;
    private float distance = 4.8f;

    private void Start() => started = Time.time + .7f;

    private void Update()
    {
        if (Input.GetKeyDown(KeyCode.Space)) started = Time.time;
        Evaluate(Time.time - started);
        if (Input.GetMouseButton(1))
        {
            yaw += Input.GetAxis("Mouse X") * 3f;
            pitch = Mathf.Clamp(pitch - Input.GetAxis("Mouse Y") * 2f, 8f, 80f);
        }
        distance = Mathf.Clamp(distance - Input.mouseScrollDelta.y * .3f, 2.5f, 8f);
        PositionCamera();
    }

    public void PositionCamera()
    {
        Vector3 target = Vector3.up * .42f;
        ViewCamera.transform.position = target +
            Quaternion.Euler(pitch, yaw, 0f) * new Vector3(0f, 0f, distance);
        ViewCamera.transform.LookAt(target);
    }

    public void Evaluate(float seconds)
    {
        bool flat = WolfFlattening.IsFlat(seconds);
        Standing.SetActive(!flat);
        Flattened.SetActive(flat);
        float height = WolfFlattening.StandingHeight(seconds);
        Standing.transform.localScale = new Vector3(1f, height, 1f);
    }

    private void OnGUI()
    {
        GUI.Box(new Rect(12, 12, 650, 72), "VALIDATION · LOUP APLATI");
        GUI.Label(new Rect(24, 38, 625, 22), "Espace ou Rejouer : impact, état aplati, retour à la normale");
        GUI.Label(new Rect(24, 59, 625, 22), "Clic droit : tourner la caméra · Molette : zoom");
        if (GUI.Button(new Rect(12, 94, 145, 38), "Rejouer")) started = Time.time;
    }
}
