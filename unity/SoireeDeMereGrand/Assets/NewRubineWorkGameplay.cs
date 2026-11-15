using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

// Gameplay adapter for the rebuilt scene. Rules come from DomainePrototype.Day/Traps;
// the plain markers are technical targets until the new environment assets arrive.
public sealed class NewRubineWorkGameplay : MonoBehaviour
{
    public NewRubineActions Actions;
    public Transform RepairTarget;
    public float RepairSeconds=3f;
    public float TrapSeconds=2f;
    public bool RepairCompleted { get; private set; }
    public int TrapCount { get; private set; }
    public int TrapsRemaining => placed.Length-TrapCount;
    public bool CanRepair => RepairTarget!=null && !RepairCompleted && Actions!=null && !Actions.IsNight &&
        Vector3.Distance(new Vector3(transform.position.x,0,transform.position.z),new Vector3(RepairTarget.position.x,0,RepairTarget.position.z))<=1.35f;
    public float Progress => Actions!=null ? Actions.WorkProgress : 0;
    public string Status { get; private set; }="";
    private readonly string[] trapNames={"Barrage","Plantes","Bain glacé","Billes"};
    private readonly bool[] placed=new bool[4];
    private readonly List<Vector3> positions=new List<Vector3>();
    private int pendingTrap=-1;
    private bool pendingRepair,restoreTorch;
    private Vector3 pendingPosition;
    private ProgressBar gauge;
    private Label notice;

    private void Start()
    {
        var root=FindFirstObjectByType<RubineLocomotionInput>().GetComponent<UIDocument>().rootVisualElement;
        if(!GetComponent<NewCharacterHud>())
        {
        var repair=new Button(()=>TryRepair()){text="Réparer [R]"};
        repair.style.position=Position.Absolute;repair.style.right=24;repair.style.bottom=272;
        repair.style.width=190;repair.style.height=48;repair.style.fontSize=18;
        repair.style.color=new Color(1,.9f,.7f);repair.style.backgroundColor=new Color(.2f,.1f,.2f);root.Add(repair);
        var trap=new Button(()=>TryPlaceTrap(0)){text="Placer piège [1]"};
        trap.style.position=Position.Absolute;trap.style.right=24;trap.style.bottom=328;
        trap.style.width=190;trap.style.height=48;trap.style.fontSize=18;
        trap.style.color=new Color(1,.9f,.7f);trap.style.backgroundColor=new Color(.2f,.1f,.2f);root.Add(trap);
        }
        gauge=new ProgressBar {title="Réparation / pose",lowValue=0,highValue=1};
        gauge.style.position=Position.Absolute;gauge.style.left=24;gauge.style.top=330;
        gauge.style.width=220;gauge.style.height=24;root.Add(gauge);
        notice=new Label("R près du repère ; pièges 1, 2, 3 ou B");
        notice.style.position=Position.Absolute;notice.style.left=24;notice.style.top=360;
        notice.style.width=280;notice.style.whiteSpace=WhiteSpace.Normal;
        notice.style.color=Color.white;root.Add(notice);
        RefreshHud();
    }
    private void Update()
    {
        if(Input.GetKeyDown(KeyCode.R))TryRepair();
        if(Input.GetKeyDown(KeyCode.Alpha1))TryPlaceTrap(0);
        if(Input.GetKeyDown(KeyCode.Alpha2))TryPlaceTrap(1);
        if(Input.GetKeyDown(KeyCode.Alpha3))TryPlaceTrap(2);
        if(Input.GetKeyDown(KeyCode.B))TryPlaceTrap(3);
        if((pendingRepair || pendingTrap>=0) && !Actions.Busy)FinishWork();
        RefreshHud();
    }
    public bool TryRepair()
    {
        if(Actions==null || RepairTarget==null)return Reject("Repère de réparation absent");
        if(Actions.Busy)return Reject("Termine d'abord l'action en cours");
        if(RepairCompleted)return Reject("Réparation déjà terminée");
        if(Actions.IsNight)return Reject("Réparation disponible le jour");
        var delta=RepairTarget.position-transform.position;delta.y=0;
        if(delta.magnitude>1.35f)return Reject("Approche-toi du repère blanc pour réparer");
        PrepareTorch();
        if(!Actions.BeginDayWork("réparation",RepairSeconds)){RestoreTorch();return Reject("Animation de réparation indisponible");}
        if(delta.sqrMagnitude>.001f)transform.rotation=Quaternion.LookRotation(delta.normalized);
        pendingRepair=true;Status="Réparation en cours";return true;
    }
    public bool TryPlaceTrap(int index)
    {
        if(Actions==null)return Reject("Action de piège indisponible");
        if(Actions.Busy)return Reject("Termine d'abord l'action en cours");
        if(Actions.IsNight)return Reject("Pièges à poser pendant le jour");
        if(index<0 || index>=trapNames.Length)return Reject("Type de piège inconnu");
        if(placed[index])return Reject(trapNames[index]+" déjà posé");
        var point=transform.position+transform.forward*.65f;point.y=0;
        if(RepairTarget!=null)
        {
            var repair=RepairTarget.position;repair.y=0;
            if(Vector3.Distance(repair,point)<1f)return Reject("Éloigne le piège de la réparation");
        }
        foreach(var prior in positions)if(Vector3.Distance(prior,point)<1.9f)
        return Reject("Éloigne-toi du piège déjà posé");
        PrepareTorch();
        if(!Actions.BeginDayWork("piège",TrapSeconds)){RestoreTorch();return Reject("Animation de piège indisponible");}
        pendingTrap=index;pendingPosition=point;Status="Pose du piège en cours";return true;
    }
    private bool Reject(string message)
    {
        Status=message;RefreshHud();return false;
    }
    private void FinishWork()
    {
        if(pendingRepair)
        {
            RepairCompleted=true;pendingRepair=false;Status="Réparation terminée";
        }
        else if(pendingTrap>=0)
        {
            placed[pendingTrap]=true;positions.Add(pendingPosition);TrapCount++;
            var marker=GameObject.CreatePrimitive(PrimitiveType.Cylinder);
            marker.name="Repère technique piège · "+trapNames[pendingTrap];
            marker.transform.position=pendingPosition+Vector3.up*.025f;
            marker.transform.localScale=new Vector3(.45f,.025f,.45f);
            var collider=marker.GetComponent<Collider>();if(collider)collider.enabled=false;
            Status=trapNames[pendingTrap]+" posé";pendingTrap=-1;
        }
        RestoreTorch();
    }
    private void PrepareTorch()
    {
        restoreTorch=Actions.TorchOn;
        if(restoreTorch)Actions.ToggleTorch();
    }
    private void RestoreTorch()
    {
        if(restoreTorch && !Actions.Busy)Actions.ToggleTorch();
        restoreTorch=false;
    }
    private void RefreshHud()
    {
        if(gauge!=null)
        {
            gauge.value=Progress;
            gauge.title=(pendingRepair?"Réparation":"Piège")+" "+Mathf.RoundToInt(Progress*100)+" %";
            gauge.style.display=pendingRepair || pendingTrap>=0 ? DisplayStyle.Flex : DisplayStyle.None;
        }
        if(notice!=null && !string.IsNullOrEmpty(Status))notice.text=Status;
    }
}
