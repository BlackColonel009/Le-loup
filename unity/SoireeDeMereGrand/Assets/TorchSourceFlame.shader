Shader "MereGrand/TorchSourceFlame"
{
 Properties {
  _MainTex("Couleur originale",2D)="white"{} [Normal] _BumpMap("Normales originales",2D)="bump"{}
  _MetallicRoughness("Metal B Rugosite G",2D)="white"{} _Color("Couleur source",Color)=(1,1,1,1)
  _MetallicFactor("Metal source",Float)=1 _RoughnessFactor("Rugosite source",Float)=1 _NormalScale("Normales source",Float)=1
  _FlameBase("Base flamme locale",Float)=.42 _FlameHeight("Hauteur flamme locale",Float)=.2
 }
 SubShader {
  Tags {"RenderType"="Opaque"} Cull Off
  CGPROGRAM
  #pragma surface surf Standard fullforwardshadows vertex:vert
  #pragma target 3.0
  sampler2D _MainTex,_BumpMap,_MetallicRoughness;
  fixed4 _Color;half _MetallicFactor,_RoughnessFactor,_NormalScale;float _FlameBase,_FlameHeight;
  struct Input {float2 uv_MainTex;float flame;};
  void vert(inout appdata_full v,out Input o) {
   UNITY_INITIALIZE_OUTPUT(Input,o);o.uv_MainTex=v.texcoord.xy;
   float f=saturate((v.vertex.y-_FlameBase)/max(.0001,_FlameHeight));o.flame=f;
   v.vertex.x+=sin(_Time.y*13+v.vertex.y*7)*_FlameHeight*.06*f;
   v.vertex.y+=sin(_Time.y*17)*_FlameHeight*.035*f;
  }
  void surf(Input IN,inout SurfaceOutputStandard o) {
   o.Albedo=tex2D(_MainTex,IN.uv_MainTex).rgb*_Color.rgb;
   fixed4 mr=tex2D(_MetallicRoughness,IN.uv_MainTex);o.Metallic=mr.b*_MetallicFactor;o.Smoothness=1-mr.g*_RoughnessFactor;
   fixed3 n=UnpackNormal(tex2D(_BumpMap,IN.uv_MainTex));n.xy*=_NormalScale;o.Normal=normalize(n);
   o.Emission=float3(1,.23,.025)*IN.flame*(2.2+.2*sin(_Time.y*22));o.Alpha=1;
  }
  ENDCG
 }
 FallBack "Standard"
}
