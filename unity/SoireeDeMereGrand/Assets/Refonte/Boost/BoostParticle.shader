Shader "MereGrand/BoostParticle"
{
    Properties
    {
        _MainTex("Particle",2D)="white"{}
        _TintColor("Tint",Color)=(1,1,1,1)
    }
    SubShader
    {
        Tags {"Queue"="Transparent" "RenderType"="Transparent" "IgnoreProjector"="True"}
        Blend SrcAlpha OneMinusSrcAlpha
        Cull Off Lighting Off ZWrite Off
        Pass
        {
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "UnityCG.cginc"
            sampler2D _MainTex;
            fixed4 _TintColor;
            struct appdata {float4 vertex:POSITION;fixed4 color:COLOR;float2 uv:TEXCOORD0;};
            struct v2f {float4 vertex:SV_POSITION;fixed4 color:COLOR;float2 uv:TEXCOORD0;};
            v2f vert(appdata v)
            {
                v2f o;o.vertex=UnityObjectToClipPos(v.vertex);o.color=v.color*_TintColor;o.uv=v.uv;
                return o;
            }
            fixed4 frag(v2f i):SV_Target
            {
                float radius=length(i.uv*2-1);
                float soft=saturate((1-radius)*2);
                return fixed4(i.color.rgb,i.color.a*soft*soft)*tex2D(_MainTex,i.uv);
            }
            ENDCG
        }
    }
}
