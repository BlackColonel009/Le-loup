Shader "MereGrand/RubineNeonOutline"
{
    Properties
    {
        _OutlineWidth("Largeur du contour",Range(0,0.03))=0.013
        _OutlineColor("Couleur du contour",Color)=(0.03,0.7,1,0.7)
    }
    SubShader
    {
        Tags {"Queue"="Transparent+1" "RenderType"="Transparent"}
        Pass
        {
            Cull Front ZWrite Off Blend SrcAlpha OneMinusSrcAlpha
            Stencil { Ref 1 Comp NotEqual Pass Keep }
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "UnityCG.cginc"
            float _OutlineWidth;
            fixed4 _OutlineColor;
            struct appdata {float4 vertex:POSITION;float3 normal:NORMAL;};
            struct v2f {float4 vertex:SV_POSITION;};
            v2f vert(appdata v)
            {
                v2f o;
                o.vertex=UnityObjectToClipPos(v.vertex+float4(normalize(v.normal)*_OutlineWidth,0));
                return o;
            }
            fixed4 frag(v2f i):SV_Target
            {
                float pulse=0.55+0.45*sin(_Time.y*4.0);
                return fixed4(_OutlineColor.rgb*(0.8+0.2*pulse),_OutlineColor.a*(0.65+0.35*pulse));
            }
            ENDCG
        }
    }
}
