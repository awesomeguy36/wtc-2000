// Falling snow: every flake keeps its own place in a box around the camera and wraps round. None falls under the roofs of the towers and the hotel.
import * as THREE from "three"; import { uniforms } from "./materials.js";
export function snowfall(scene) {
  const make = (n, B) => { const a = new Float32Array(n * 3); for (let i = 0; i < a.length; i++) a[i] = Math.random(); const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.BufferAttribute(a, 3));
    const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { ...uniforms, B: { value: B }, px: { value: 900 } }, vertexShader: `uniform float uT,uS,B,px; uniform vec4 uH; uniform vec2 uHd; varying float a;
 void main(){ vec3 c=position*B; float sp=mix(.7,1.3,fract(position.x*7.3+position.z*3.1)); vec3 v=vec3(.35,-sp,.22)*uT+vec3(sin(uT*1.3+position.x*40.),0.,cos(uT*1.1+position.y*40.))*.14; vec3 q=(c+v-cameraPosition)/B; vec3 t=cameraPosition+(q-floor(q)-.5)*B;
 vec2 A=abs(t.xz-vec2(-34.77,-51.64)),D=abs(t.xz-vec2(34.77,51.64)); float hide=step(min(max(A.x,A.y),max(D.x,D.y)),32.)*step(t.y,417.5); vec2 hq=t.xz-uH.xy; float hs=dot(hq,uHd),ht=dot(hq,vec2(uHd.y,-uHd.x)); hide=max(hide,step(-1.,hs)*step(hs,62.)*step(-.6,ht)*step(ht,31.)*step(t.y,60.)); hide=max(hide,step(t.y,-.6));
 vec4 e=viewMatrix*vec4(t,1.); gl_Position=projectionMatrix*e; float s=px*mix(.020,.050,fract(position.y*13.7))/max(.4,-e.z); a=min(1.,s/1.6)*uS*smoothstep(B*.5,B*.36,length(t-cameraPosition))*smoothstep(.35,1.1,-e.z); gl_PointSize=clamp(s,1.6,14.); if(hide>.5||uS<.05) gl_Position=vec4(2.,2.,2.,1.); }`,
      fragmentShader: `uniform float uN; varying float a; void main(){ float r=length(gl_PointCoord-.5)*2.; gl_FragColor=vec4(mix(vec3(.86,.89,.95),vec3(.30,.26,.22),uN),a*.85*smoothstep(1.,.35,r)); }` });
    const p = new THREE.Points(g, m); p.frustumCulled = false; p.renderOrder = 5; p.visible = false; scene.add(p); return p; };
  const P = [make(14000, 26), make(16000, 78)]; return { update(h, fov) { const on = uniforms.uS.value > .05; for (const p of P) { p.visible = on; p.material.uniforms.px.value = h / (2 * Math.tan(fov * Math.PI / 360)); } } };
}
