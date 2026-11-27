Shader "RelayZero/Surface"
{
    Properties
    {
        _Color("Color", Color) = (1,1,1,1)
        _EmissionColor("Emission", Color) = (0,0,0,1)
        _Metallic("Metallic", Range(0,1)) = 0
        _Glossiness("Smoothness", Range(0,1)) = .2
        _DetailTex("Surface detail (R: contrast, G: smoothness)", 2D) = "gray" {}
        _DetailStrength("Detail contrast", Range(0,1)) = 0
    }
    SubShader
    {
        Tags { "RenderType" = "Opaque" }
        LOD 200
        CGPROGRAM
        // One per-pixel key light. Fill fixtures use the ForwardBase vertex lights.
        #pragma surface surf Standard noforwardadd fullforwardshadows addshadow
        #pragma target 3.0

        struct Input { float2 uv_DetailTex; };
        sampler2D _DetailTex;
        fixed4 _Color, _EmissionColor;
        half _Metallic, _Glossiness, _DetailStrength;

        void surf(Input IN, inout SurfaceOutputStandard o)
        {
            half2 detail = tex2D(_DetailTex, IN.uv_DetailTex).rg - .5;
            o.Albedo = _Color.rgb * (1 + detail.r * _DetailStrength * 1.8);
            o.Emission = _EmissionColor.rgb;
            o.Metallic = _Metallic;
            o.Smoothness = saturate(_Glossiness + detail.g * _DetailStrength * .55);
            o.Alpha = _Color.a;
        }
        ENDCG
    }
    Fallback "Diffuse"
}
