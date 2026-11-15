using System.Collections.Generic;
using UnityEngine;

public sealed partial class DomainePrototype
{
    private const float HouseLeft = -20f, HouseRight = 4f, HouseFront = 5f, HouseBack = 25f;
    private const float AtticFloorY = 3.2f;
    private const int AtticLayer = 10;
    private readonly List<Transform> councilSeats = new();

    private void CreateRebuiltInterior()
    {
        Color plaster = new Color(.91f,.81f,.62f);
        CreateHouseFloorAndCellar(Wood);
        // Ground floor: 24 x 20 metres. The existing interactive props retain their anchors.
        InteriorWall("Façade ouest",-20,5,-20,10.5f,0,3.2f,plaster);
        InteriorWall("Façade ouest",-20,13.5f,-20,25,0,3.2f,plaster);
        InteriorWall("Façade est",4,5,4,25,0,3.2f,plaster);
        InteriorWall("Façade sud",-20,5,-9.2f,5,0,3.2f,plaster);
        InteriorWall("Façade sud",-6.8f,5,4,5,0,3.2f,plaster);
        InteriorWall("Façade nord",-20,25,-9.4f,25,0,3.2f,plaster);
        InteriorWall("Façade nord",-6.6f,25,4,25,0,3.2f,plaster);
        GardenPortalBarrier(new Vector3(-20,1.4f,12));
        // Wide openings form a loop through the hall, kitchen, reserve and salon.
        InteriorWall("Cuisine · cloison",-11,5,-11,6.5f,0,2.8f,plaster);
        InteriorWall("Cuisine · cloison",-11,10.2f,-11,12.8f,0,2.8f,plaster);
        InteriorWall("Salon · cloison",-5,5,-5,6.2f,0,2.8f,plaster);
        InteriorWall("Salon · cloison",-5,10.5f,-5,12.8f,0,2.8f,plaster);
        InteriorWall("Réserve · cloison",-20,14,-16,14,0,2.8f,plaster);
        InteriorWall("Réserve · cloison",-12.4f,14,-11,14,0,2.8f,plaster);
        InteriorWall("Réserve · cloison",-11,17,-11,25,0,2.8f,plaster);
        TileHouseFloor(-19.7f,-11.3f,5.3f,13.7f,.012f,"Dallage");

        HouseFurniture("Plan de travail",new Vector3(-18.8f,.55f,7.8f),new Vector3(1.1f,1.1f,3.5f),Sand,.19f);
        HouseFurniture("Table de cuisine",new Vector3(-14.2f,.46f,10.5f),new Vector3(2.2f,.92f,1.8f),Wood,.17f);
        foreach (Vector3 position in new[] { new Vector3(-14.2f,.4f,8.9f),new Vector3(-14.2f,.4f,12.1f),new Vector3(-16f,.4f,10.5f),new Vector3(-12.4f,.4f,10.5f) })
            HouseFurniture("Chaise",position,new Vector3(.6f,.8f,.6f),Wood,.1f);
        HouseFurniture("Fauteuil",new Vector3(-1.5f,.52f,8.2f),new Vector3(1.1f,1.04f,.95f),Violet,.21f);
        HouseFurniture("Fauteuil",new Vector3(1.2f,.52f,11.2f),new Vector3(1.1f,1.04f,.95f),Violet,.21f);
        HouseFurniture("Chaise",new Vector3(-3f,.4f,12.8f),new Vector3(.6f,.8f,.6f),Wood,.1f);
        HouseBox("Salon · tapis",new Vector3(-1.2f,.015f,10f),new Vector3(6f,.025f,5f),Red,false);
        PlaceSizedScenery("Cheminee",InteriorPoint(new Vector3(3.3f,0f,10f)),new Vector3(1.8f,2.3f,.7f),270f);
        HouseFurniture("Bibliothèque",new Vector3(-12.2f,.9f,19f),new Vector3(1.1f,1.8f,.55f),Wood,.18f);
        for(int i=0;i<3;i++)
            HouseFurniture("Coffre",new Vector3(-13.2f+i*1.25f,.35f,23.8f),new Vector3(1f,.7f,.7f),Sand,.12f);
        CreateAtticLayout(plaster);
        CreateCouncilRoom(plaster);
        foreach(Vector3 p in new[]{new Vector3(-18.9f,2.4f,14.8f),new Vector3(2.9f,2.4f,7),new Vector3(-7.8f,2.4f,24),new Vector3(-11.8f,-.8f,17)})
            InteriorLamp(p);
    }

    private void InteriorWall(string name,float x1,float z1,float x2,float z2,float floor,float height,Color color)
    {
        bool alongZ=Mathf.Abs(z2-z1)>Mathf.Abs(x2-x1);
        Vector3 center=new Vector3((x1+x2)/2,floor+height/2,(z1+z2)/2);
        Vector3 size=alongZ ? new Vector3(.22f,height,Mathf.Abs(z2-z1)) : new Vector3(Mathf.Abs(x2-x1),height,.22f);
        Box(name,InteriorPoint(center),size,color);
        foreach(float y in new[]{floor+.12f,floor+height-.12f})
            Box(name+" · poutre",InteriorPoint(new Vector3(center.x,y,center.z)),new Vector3(size.x+.04f,.16f,size.z+.04f),Wood,false);
        float length=alongZ?size.z:size.x;
        for(float at=0;at<=length+.01f;at+=Mathf.Max(.1f,length/Mathf.Max(1,Mathf.CeilToInt(length/3f))))
        {
            Vector3 p=alongZ?new Vector3(x1,center.y,Mathf.Min(z1,z2)+at):new Vector3(Mathf.Min(x1,x2)+at,center.y,z1);
            Box(name+" · montant",InteriorPoint(p),new Vector3(.19f,height,.19f),Wood,false);
        }
    }

    private void RoomFloor(string name,float left,float right,float start,float end,float y,string asset="Parquet")
    {
        GameObject floor=Box(name,InteriorPoint(new Vector3((left+right)/2,y-.15f,(start+end)/2)),
            new Vector3(right-left,.3f,end-start),Wood);
        if(Resources.Load<GameObject>("GameArt/"+asset)!=null)
        {
            floor.GetComponent<Renderer>().enabled=false;
            TileHouseFloor(left,right,start,end,y,asset);
        }
    }

    private void CreateAtticLayout(Color plaster)
    {
        RoomFloor("Grenier · sol",HouseLeft,EastStairLeft,5,25,AtticFloorY);
        RoomFloor("Grenier · sol",EastStairLeft,EastStairRight,5,EastStairStart,AtticFloorY);
        RoomFloor("Grenier · palier",EastStairLeft,EastStairRight,EastStairEnd,25,AtticFloorY);
        RoomFloor("Grenier · sol",EastStairRight,HouseRight,5,25,AtticFloorY);
        BuildInteriorStair("Escalier du grenier",EastStairLeft,EastStairRight,EastStairStart,EastStairEnd,0,AtticFloorY);
        foreach(float x in new[]{HouseLeft,HouseRight})
            InteriorWall("Grenier · mur bas",x,5,x,25,AtticFloorY,1.2f,plaster);
        foreach(float z in new[]{5f,25f})
            InteriorWall("Grenier · pignon",HouseLeft,z,HouseRight,z,AtticFloorY,2.5f,plaster);
        foreach(float z in new[]{6.5f,11.5f,16.5f,23.8f})
        {
            Box("Grenier · charpente",InteriorPoint(new Vector3(-8,5.7f,z)),new Vector3(23.8f,.17f,.18f),Wood,false);
            foreach(float x in new[]{-18.5f,2.5f})
                Box("Grenier · pilier",InteriorPoint(new Vector3(x,4.45f,z)),new Vector3(.2f,2.5f,.2f),Wood,false);
        }
        InteriorWall("Grenier · alcôve",-14,5,-14,10,AtticFloorY,2.4f,plaster);
        InteriorWall("Grenier · alcôve",-14,18,-14,25,AtticFloorY,2.4f,plaster);
        HouseFurniture("Coffre",new Vector3(-18,AtticFloorY+.35f,7.5f),new Vector3(1.2f,.7f,.8f),Sand,.14f);
        foreach(float x in new[]{-10f,-7f,-4f})
            HouseFurniture("Coffre",new Vector3(x,AtticFloorY+.35f,6.1f),new Vector3(1.2f,.7f,.8f),Sand,.14f);
        HouseFurniture("Table du grenier",new Vector3(-7,AtticFloorY+.46f,20),new Vector3(2.2f,.92f,1.6f),Wood,.17f);
        HouseFurniture("Bibliothèque",new Vector3(-18.8f,AtticFloorY+.9f,21f),new Vector3(1.2f,1.8f,.55f),Wood,.18f);
        foreach(Vector3 p in new[]{new Vector3(-13,5.3f,6),new Vector3(-3,5.3f,24)}) InteriorLamp(p);
    }

    private void CreateCouncilRoom(Color plaster)
    {
        RoomFloor("Conseil · passage",-9.4f,-6.6f,25,29,0);
        foreach(float x in new[]{-9.4f,-6.6f}) InteriorWall("Conseil · passage",x,25,x,29,0,3.2f,plaster);
        RoomFloor("Conseil · sol",-16,0,29,41,0);
        InteriorWall("Conseil · mur",-16,29,-9.4f,29,0,3.5f,plaster);
        InteriorWall("Conseil · mur",-6.6f,29,0,29,0,3.5f,plaster);
        InteriorWall("Conseil · mur",0,29,0,41,0,3.5f,plaster);
        InteriorWall("Conseil · mur",-16,41,0,41,0,3.5f,plaster);
        InteriorWall("Conseil · mur",-16,29,-16,33.5f,0,3.5f,plaster);
        InteriorWall("Conseil · mur",-16,36.5f,-16,41,0,3.5f,plaster);
        HouseFurniture("Table du conseil",new Vector3(-8,.48f,35),new Vector3(8f,.96f,3.6f),Wood,.3f);
        for(int side=-1;side<=1;side+=2)
        {
            for(int i=0;i<8;i++) CouncilChair(new Vector3(-11.5f+i,.45f,35+side*2.9f),side<0?0f:180f);
            for(int i=0;i<2;i++) CouncilChair(new Vector3(-8+side*5.2f,.45f,34+i*2f),side<0?90f:270f);
        }
        PlaceScenery("PorteMaison",InteriorPoint(new Vector3(-16,0,35)),2.4f,90f);
        GardenPortalBarrier(new Vector3(-16,1.4f,35));
        foreach(Vector3 p in new[]{new Vector3(-14.8f,2.4f,30.4f),new Vector3(-1.2f,2.4f,30.4f),new Vector3(-14.8f,2.4f,39.6f),new Vector3(-1.2f,2.4f,39.6f)}) InteriorLamp(p);
    }

    private void CouncilChair(Vector3 point,float yaw)
    {
        GameObject chair=HouseFurniture("Chaise du conseil",point,new Vector3(.65f,.9f,.65f),Wood,.1f);
        chair.transform.rotation=Quaternion.Euler(0,yaw,0);
        var seat=new GameObject("Place au conseil "+(councilSeats.Count+1)).transform;
        seat.SetParent(chair.transform,false);
        seat.localPosition=new Vector3(0,.15f,0);
        councilSeats.Add(seat);
    }

    private void InteriorLamp(Vector3 point)
    {
        PlaceScenery("Lanterne",InteriorPoint(point),.6f);
        var lamp=new GameObject("Lumière intérieure");lamp.transform.SetParent(transform,false);
        lamp.transform.position=InteriorPoint(point+Vector3.up*.25f);
        var light=lamp.AddComponent<Light>();light.type=LightType.Point;
        light.color=new Color(1f,.79f,.47f);light.intensity=2.2f;light.range=7f;
        light.shadows=LightShadows.Soft;
        light.cullingMask=(1<<(point.y<-.3f?CellarLayer:point.y>3.2f?AtticLayer:UpperHouseLayer))|1;
    }

    private void GardenPortalBarrier(Vector3 point)
    {
        var threshold=Box("Seuil du jardin · interaction",InteriorPoint(point),new Vector3(.18f,2.8f,3f),Wood);
        threshold.GetComponent<Renderer>().enabled=false;
    }
}
