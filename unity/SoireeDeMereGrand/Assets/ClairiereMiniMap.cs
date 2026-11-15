using System;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.UIElements;

// Lightweight parchment map drawn once from the actual 2D landscape positions.
public sealed class ClairiereMiniMap : MonoBehaviour
{
    const int Width=512,Height=384;
    const float MinX=-90,MaxX=90,MinZ=-65,MaxZ=65;
    static readonly Color32 Paper=new Color32(224,205,163,255);
    static readonly Color32 Forest=new Color32(63,91,65,255);
    static readonly Color32 Path=new Color32(171,130,84,255);
    static readonly Color32 River=new Color32(61,116,136,255);
    static readonly Color32 Ink=new Color32(65,42,39,255);
    RubineLocomotionMotor motor;
    Scene map;
    UIDocument document;
    Texture2D texture;
    Color32[] pixels;
    VisualElement smallImage,largeImage,smallMarker,largeMarker,parchment;
    bool expanded;

    public ClairiereMiniMap Initialize(RubineLocomotionMotor player,Scene landscape)
    {motor=player;map=landscape;return this;}

    void Start()
    {
        document=GetComponent<UIDocument>();
        if(!document || !motor || !map.IsValid())return;
        var root=document.rootVisualElement;
        var compact=new Button(Open){text="CARTE · AGRANDIR"};root.Add(compact);
        compact.style.position=Position.Absolute;
        compact.style.right=Screen.width-Screen.safeArea.xMax+24;
        compact.style.top=Screen.height-Screen.safeArea.yMax+18;
        compact.style.width=182;compact.style.height=145;
        compact.style.backgroundColor=new Color(.16f,.08f,.17f,.97f);
        compact.style.color=new Color(.95f,.79f,.49f);compact.style.fontSize=13;
        compact.style.borderTopWidth=1;compact.style.borderBottomWidth=1;
        compact.style.borderLeftWidth=1;compact.style.borderRightWidth=1;
        compact.style.borderTopColor=compact.style.borderBottomColor=
            compact.style.borderLeftColor=compact.style.borderRightColor=new Color(.85f,.69f,.40f);
        smallImage=Image(compact,166,108);
        smallMarker=Marker(smallImage);

        parchment=new VisualElement();root.Add(parchment);
        parchment.style.position=Position.Absolute;parchment.style.left=Length.Percent(12);
        parchment.style.right=Length.Percent(12);parchment.style.top=Length.Percent(6);
        parchment.style.bottom=Length.Percent(6);
        parchment.style.backgroundColor=new Color(.78f,.65f,.44f,.98f);
        parchment.style.borderTopWidth=5;parchment.style.borderBottomWidth=5;
        parchment.style.borderLeftWidth=5;parchment.style.borderRightWidth=5;
        parchment.style.borderTopColor=parchment.style.borderBottomColor=
            parchment.style.borderLeftColor=parchment.style.borderRightColor=new Color(.37f,.23f,.16f);
        parchment.style.alignItems=Align.Center;
        var heading=new Label("LA CLAIRIÈRE DE MÈRE-GRAND");parchment.Add(heading);
        heading.style.color=new Color(.26f,.14f,.13f);heading.style.fontSize=25;
        heading.style.marginTop=12;heading.style.marginBottom=6;
        largeImage=Image(parchment,0,0);
        largeImage.style.width=Length.Percent(92);largeImage.style.flexGrow=1;
        largeImage.style.marginBottom=10;
        largeMarker=Marker(largeImage);
        var close=new Button(Close){text="Refermer la carte"};parchment.Add(close);
        close.style.height=45;close.style.marginBottom=12;close.style.paddingLeft=20;
        close.style.paddingRight=20;close.style.backgroundColor=new Color(.21f,.11f,.16f);
        close.style.color=new Color(.96f,.79f,.50f);close.style.fontSize=18;
        parchment.style.display=DisplayStyle.None;
        DrawMap();
    }

    static VisualElement Image(VisualElement parent,float width,float height)
    {
        var image=new VisualElement();parent.Add(image);
        image.style.position=Position.Relative;
        if(width>0)image.style.width=width;
        if(height>0)image.style.height=height;
        image.style.backgroundColor=new Color(.86f,.76f,.55f);
        image.style.unityBackgroundScaleMode=ScaleMode.StretchToFill;
        return image;
    }
    static VisualElement Marker(VisualElement image)
    {
        var marker=new VisualElement(){pickingMode=PickingMode.Ignore};image.Add(marker);
        marker.style.position=Position.Absolute;marker.style.width=12;marker.style.height=12;
        marker.style.borderTopLeftRadius=6;marker.style.borderTopRightRadius=6;
        marker.style.borderBottomLeftRadius=6;marker.style.borderBottomRightRadius=6;
        marker.style.backgroundColor=new Color(.9f,.13f,.15f);
        return marker;
    }
    void Update()
    {
        if(!motor)return;
        PlaceMarker(smallImage,smallMarker);
        if(expanded)PlaceMarker(largeImage,largeMarker);
    }
    void PlaceMarker(VisualElement image,VisualElement marker)
    {
        if(image==null || marker==null)return;
        var p=motor.transform.position;
        marker.style.left=Mathf.Clamp01((p.x-MinX)/(MaxX-MinX))*image.contentRect.width-6;
        marker.style.top=(1-Mathf.Clamp01((p.z-MinZ)/(MaxZ-MinZ)))*image.contentRect.height-6;
    }
    public void Open(){expanded=true;parchment.style.display=DisplayStyle.Flex;if(motor)motor.MenuOpen=true;}
    public void Close(){expanded=false;parchment.style.display=DisplayStyle.None;if(motor)motor.MenuOpen=false;}
    void OnDisable(){if(motor)motor.MenuOpen=false;if(texture)Destroy(texture);}

    void DrawMap()
    {
        pixels=new Color32[Width*Height];
        var random=new System.Random(15112026);
        for(int i=0;i<pixels.Length;i++)
        {
            int d=random.Next(-5,6);
            pixels[i]=new Color32((byte)(Paper.r+d),(byte)(Paper.g+d),(byte)(Paper.b+d),255);
        }
        foreach(var root in map.GetRootGameObjects())
        foreach(var t in root.GetComponentsInChildren<Transform>(true))
        {
            var p=t.position;int x=PixelX(p.x),y=PixelY(p.z);
            if(t.name.StartsWith("Forêt · arbre") || t.name.StartsWith("Forêt ") ||
               t.name.Contains(" · mur "))Disc(x,y,3,Forest);
        }
        foreach(var root in map.GetRootGameObjects())
        foreach(var t in root.GetComponentsInChildren<Transform>(true))
        {
            var p=t.position;int x=PixelX(p.x),y=PixelY(p.z);
            if(t.name.Contains(" · image 2D") && t.parent && t.parent.name.StartsWith("Chemins"))Disc(x,y,5,Path);
            if(t.name.StartsWith("Massif de fleurs"))Disc(x,y,2,new Color32(171,80,91,255));
            if(t.name.Contains("lanterne") || t.name.Contains("Lanterne"))Disc(x,y,2,new Color32(230,170,68,255));
            if(t.name.Contains("tronc de transport"))Disc(x,y,5,new Color32(106,69,112,255));
        }
        var river=new[]{new Vector2(-29,65),new Vector2(-27,46),new Vector2(-33,29),
            new Vector2(-29,13),new Vector2(-24,-3),new Vector2(-27,-22),
            new Vector2(-22,-42),new Vector2(-21,-65)};
        for(int i=0;i<river.Length-1;i++)Line(river[i],river[i+1],7,River);
        Disc(PixelX(-60),PixelY(-30),22,River);
        Rect(PixelX(52)-15,PixelY(12)-10,30,20,Ink);
        Rect(PixelX(52)-12,PixelY(12)-7,24,14,new Color32(171,108,76,255));
        texture=new Texture2D(Width,Height,TextureFormat.RGBA32,false);
        texture.SetPixels32(pixels);texture.Apply(false,true);
        if(smallImage!=null)smallImage.style.backgroundImage=texture;
        if(largeImage!=null)largeImage.style.backgroundImage=texture;
    }
    static int PixelX(float x)=>Mathf.RoundToInt((x-MinX)/(MaxX-MinX)*(Width-1));
    static int PixelY(float z)=>Mathf.RoundToInt((z-MinZ)/(MaxZ-MinZ)*(Height-1));
    void Disc(int cx,int cy,int radius,Color32 color)
    {
        for(int y=Mathf.Max(0,cy-radius);y<=Mathf.Min(Height-1,cy+radius);y++)
        for(int x=Mathf.Max(0,cx-radius);x<=Mathf.Min(Width-1,cx+radius);x++)
            if((x-cx)*(x-cx)+(y-cy)*(y-cy)<=radius*radius)pixels[y*Width+x]=color;
    }
    void Line(Vector2 a,Vector2 b,int radius,Color32 color)
    {
        int steps=Mathf.CeilToInt(Vector2.Distance(a,b)*3);
        for(int i=0;i<=steps;i++){var p=Vector2.Lerp(a,b,(float)i/steps);Disc(PixelX(p.x),PixelY(p.y),radius,color);}
    }
    void Rect(int x,int y,int w,int h,Color32 color)
    {for(int yy=Mathf.Max(0,y);yy<Mathf.Min(Height,y+h);yy++)for(int xx=Mathf.Max(0,x);xx<Mathf.Min(Width,x+w);xx++)pixels[yy*Width+xx]=color;}
}
