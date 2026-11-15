using UnityEngine;

public sealed partial class DomainePrototype
{
    private const int UpperHouseLayer=8, CellarLayer=9;
    private const float CellarFloorY=-3.2f;
    private const float WestStairLeft=-18.8f,WestStairRight=-15.8f,WestStairStart=15.5f,WestStairEnd=23.5f;
    private const float EastStairLeft=.3f,EastStairRight=3.3f,EastStairStart=14f,EastStairEnd=22f;

    private void CreateHouseFloorAndCellar(Color tile)
    {
        RoomFloor("Rez-de-chaussée · sol",HouseLeft,WestStairLeft,5,25,0);
        RoomFloor("Rez-de-chaussée · sol",WestStairLeft,WestStairRight,5,WestStairStart,0);
        RoomFloor("Rez-de-chaussée · palier",WestStairLeft,WestStairRight,WestStairEnd,25,0);
        RoomFloor("Rez-de-chaussée · sol",WestStairRight,HouseRight,5,25,0);
        RoomFloor("Sous-sol · dallage",HouseLeft,HouseRight,5,25,CellarFloorY,"Dallage");
        Color stone=new Color(.55f,.54f,.46f);
        foreach(float x in new[]{HouseLeft,HouseRight}) InteriorWall("Sous-sol · mur",x,5,x,25,CellarFloorY,2.8f,stone);
        foreach(float z in new[]{5f,25f}) InteriorWall("Sous-sol · mur",HouseLeft,z,HouseRight,z,CellarFloorY,2.8f,stone);
        InteriorWall("Sous-sol · réserve",-11,5,-11,12.8f,CellarFloorY,2.8f,stone);
        InteriorWall("Sous-sol · atelier",-5,5,-5,12.8f,CellarFloorY,2.8f,stone);
        BuildInteriorStair("Escalier du sous-sol",WestStairLeft,WestStairRight,WestStairStart,WestStairEnd,0,CellarFloorY);
        HouseFurniture("Bibliothèque",new Vector3(-18.8f,CellarFloorY+.9f,7f),new Vector3(1.1f,1.8f,.55f),Wood,.18f);
        HouseFurniture("Table d’atelier",new Vector3(.8f,CellarFloorY+.46f,9f),new Vector3(2.4f,.92f,1.6f),Wood,.17f);
        for(int i=0;i<4;i++)
            HouseFurniture("Coffre",new Vector3(-13.2f+i*1.5f,CellarFloorY+.35f,21.7f),new Vector3(1f,.7f,.75f),Sand,.12f);
    }

    private void BuildInteriorStair(string name,float left,float right,float start,float end,float lowerStart,float upperEnd)
    {
        float run=end-start, rise=upperEnd-lowerStart;
        float angle=Mathf.Atan2(rise,run);
        float y=(lowerStart+upperEnd)/2-Mathf.Cos(angle)*.1f;
        GameObject ramp=Box(name+" · collision",InteriorPoint(new Vector3((left+right)/2,y,(start+end)/2)),
            new Vector3(right-left,.2f,Mathf.Sqrt(run*run+rise*rise)+.08f),Wood);
        ramp.transform.rotation=Quaternion.Euler(-angle*Mathf.Rad2Deg,0,0);
        ramp.GetComponent<Renderer>().enabled=false;
        int steps=Mathf.CeilToInt(Mathf.Abs(rise)/.2f);
        for(int i=0;i<steps;i++)
        {
            float t=(i+.5f)/steps;
            PlaceSizedScenery("Parquet",InteriorPoint(new Vector3((left+right)/2,Mathf.Lerp(lowerStart,upperEnd,t)-.04f,Mathf.Lerp(start,end,t))),
                new Vector3(right-left,.08f,run/steps+.025f));
        }
        foreach(float x in new[]{left,right})
        {
            var rail=Box(name+" · rampe",InteriorPoint(new Vector3(x,(lowerStart+upperEnd)/2+.72f,(start+end)/2)),
                new Vector3(.1f,.12f,Mathf.Sqrt(run*run+rise*rise)),Wood,false);
            rail.transform.rotation=Quaternion.Euler(-angle*Mathf.Rad2Deg,0,0);
            for(int i=0;i<=4;i++)
            {
                float t=i/4f;
                Box(name+" · balustre",InteriorPoint(new Vector3(x,Mathf.Lerp(lowerStart,upperEnd,t)+.36f,Mathf.Lerp(start,end,t))),
                    new Vector3(.09f,.72f,.09f),Wood);
            }
        }
    }

    private static Vector3 CellarExitTarget(Vector3 local)
    {
        float x=(WestStairLeft+WestStairRight)/2;
        if(IsOnCellarRamp(local)) return InteriorPoint(new Vector3(x,0,WestStairStart-.6f));
        if(local.z<24f) return InteriorPoint(new Vector3(local.x,CellarFloorY,24.2f));
        if(Mathf.Abs(local.x-x)>.25f) return InteriorPoint(new Vector3(x,CellarFloorY,24.2f));
        return InteriorPoint(new Vector3(x,0,WestStairStart-.6f));
    }

    private static bool IsOnCellarRamp(Vector3 local)=>OnStairSurface(local,WestStairLeft,WestStairRight,WestStairStart,WestStairEnd,0,CellarFloorY);
    private static bool IsOnAtticRamp(Vector3 local)=>OnStairSurface(local,EastStairLeft,EastStairRight,EastStairStart,EastStairEnd,0,AtticFloorY);
    private static bool OnStairSurface(Vector3 p,float left,float right,float start,float end,float from,float to)
    {
        if(p.x<left || p.x>right || p.z<start || p.z>end) return false;
        return Mathf.Abs(p.y-Mathf.Lerp(from,to,Mathf.InverseLerp(start,end,p.z)))<=.35f;
    }
    private static bool WouldCoverCellarOpening(Vector3 c,Vector3 e)=>
        c.x+e.x>WestStairLeft && c.x-e.x<WestStairRight && c.z+e.z>WestStairStart && c.z-e.z<WestStairEnd;

    private void PrepareCellarVisibility()
    {
        foreach(Renderer item in GetComponentsInChildren<Renderer>(true))
        {
            Vector3 p=item.transform.position;
            if(IsInHouse(p)) item.gameObject.layer=p.y<-.3f?CellarLayer:
                HouseLocal(item.bounds.center).z>25f || item.name.StartsWith("Façade") ? UpperHouseLayer:
                item.bounds.center.y>=AtticFloorY-.3f?AtticLayer:UpperHouseLayer;
        }
    }
}
