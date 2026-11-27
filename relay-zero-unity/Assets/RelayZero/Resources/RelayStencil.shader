Shader "RelayZero/Floor Stencil"
{
    Properties { _MainTex("Stencil", 2D) = "white" {} }
    SubShader
    {
        Tags { "Queue"="Transparent" "RenderType"="Transparent" }
        ZWrite Off
        Blend SrcAlpha OneMinusSrcAlpha
        Pass
        {
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_fog
            #include "UnityCG.cginc"

            sampler2D _MainTex;
            struct Varyings
            {
                float4 position : SV_POSITION;
                float2 uv : TEXCOORD0;
                UNITY_FOG_COORDS(1)
            };

            Varyings vert(appdata_base input)
            {
                Varyings output;
                output.position = UnityObjectToClipPos(input.vertex);
                output.uv = input.texcoord.xy;
                UNITY_TRANSFER_FOG(output, output.position);
                return output;
            }

            fixed4 frag(Varyings input) : SV_Target
            {
                fixed4 ink = tex2D(_MainTex, input.uv);
                UNITY_APPLY_FOG(input.fogCoord, ink);
                return ink;
            }
            ENDCG
        }
    }
}
