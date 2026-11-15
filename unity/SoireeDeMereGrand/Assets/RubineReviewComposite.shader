Shader "Hidden/MereGrand/ReviewComposite"
{
    Properties { _MainTex("Scene",2D)="black"{} _OverlayTex("UI",2D)="black"{} }
    SubShader
    {
        Cull Off ZWrite Off ZTest Always
        Pass
        {
            CGPROGRAM
            #pragma vertex vert_img
            #pragma fragment frag
            #include "UnityCG.cginc"
            sampler2D _MainTex,_OverlayTex;
            fixed4 frag(v2f_img i):SV_Target
            {
                fixed4 scene=tex2D(_MainTex,i.uv);
                fixed4 ui=tex2D(_OverlayTex,i.uv);
                return fixed4(ui.rgb+scene.rgb*(1-ui.a),1);
            }
            ENDCG
        }
    }
}
