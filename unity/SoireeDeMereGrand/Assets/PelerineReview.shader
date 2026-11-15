Shader "MereGrand/PelerineReference"
{
    Properties
    {
        _MainTex("Couleur originale",2D)="white"{}
        [Normal] _BumpMap("Normales originales",2D)="bump"{}
        _MetallicRoughness("Metal B / Rugosite G",2D)="white"{}
        _Color("Couleur du GLB",Color)=(1,1,1,1)
        _MetallicFactor("Metal du GLB",Range(0,1))=1
        _RoughnessFactor("Rugosite du GLB",Range(0,1))=1
        _NormalScale("Normales du GLB",Float)=1
        _EmissionMap("Emission originale",2D)="black"{}
        _EmissionColor("Emission du GLB",Color)=(0,0,0,1)
    }
    SubShader
    {
        Tags {"RenderType"="Opaque"}
        Cull Off
        CGPROGRAM
        #pragma surface surf Standard fullforwardshadows
        #pragma target 3.0
        sampler2D _MainTex,_BumpMap,_MetallicRoughness,_EmissionMap;
        fixed4 _Color,_EmissionColor;
        half _MetallicFactor,_RoughnessFactor,_NormalScale;
        struct Input {float2 uv_MainTex;};
        void surf(Input IN,inout SurfaceOutputStandard o)
        {
            o.Albedo=tex2D(_MainTex,IN.uv_MainTex).rgb*_Color.rgb;
            fixed4 mr=tex2D(_MetallicRoughness,IN.uv_MainTex);
            o.Metallic=mr.b*_MetallicFactor;
            o.Smoothness=1-mr.g*_RoughnessFactor;
            fixed3 normal=UnpackNormal(tex2D(_BumpMap,IN.uv_MainTex));
            normal.xy*=_NormalScale;
            o.Normal=normalize(normal);
            o.Emission=tex2D(_EmissionMap,IN.uv_MainTex).rgb*_EmissionColor.rgb;
            o.Alpha=1;
        }
        ENDCG
    }
    FallBack "Standard"
}
