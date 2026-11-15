Shader "MereGrand/PelerineSource"
{
    Properties
    {
        _MainTex("Couleur originale",2D)="white"{}
        [Normal] _BumpMap("Normales originales",2D)="bump"{}
        _MetallicMap("Metal original",2D)="black"{}
        _RoughnessMap("Rugosite originale",2D)="white"{}
        _Color("Teinte",Color)=(1,1,1,1)
    }
    SubShader
    {
        Tags {"RenderType"="Opaque"}
        Cull Off
        CGPROGRAM
        #pragma surface surf Standard fullforwardshadows
        #pragma target 3.0
        sampler2D _MainTex,_BumpMap,_MetallicMap,_RoughnessMap;
        fixed4 _Color;
        struct Input {float2 uv_MainTex;};
        void surf(Input IN,inout SurfaceOutputStandard o)
        {
            o.Albedo=tex2D(_MainTex,IN.uv_MainTex).rgb*_Color.rgb;
            o.Metallic=tex2D(_MetallicMap,IN.uv_MainTex).r;
            o.Smoothness=1-tex2D(_RoughnessMap,IN.uv_MainTex).r;
            o.Normal=UnpackNormal(tex2D(_BumpMap,IN.uv_MainTex));
            o.Alpha=1;
        }
        ENDCG
    }
    FallBack "Standard"
}
