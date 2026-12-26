// Disegna le scene della prima versione (25/12/2026) con Chromium senza schermo. Uso: node render.cjs lavori.json
const fs = require('fs'), path = require('path');
const { chromium } = require('playwright');
(async () => {
  const jobs = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const pg = await b.newPage(); pg.setDefaultTimeout(0);
  for (const j of jobs) {
    const r = await pg.evaluate(async ({ w, h, fs, t }) => {
      const gl = document.createElement('canvas').getContext('webgl2'); gl.getExtension('EXT_color_buffer_float');
      const sh = (t, s) => { const x = gl.createShader(t); gl.shaderSource(x, s); gl.compileShader(x); if (!gl.getShaderParameter(x, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(x)); return x; };
      const p = gl.createProgram();
      gl.attachShader(p, sh(gl.VERTEX_SHADER, '#version 300 es\nvoid main(){vec2 v=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(v*2.-1.,0,1);}'));
      gl.attachShader(p, sh(gl.FRAGMENT_SHADER, fs)); gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p));
      gl.useProgram(p); gl.bindFramebuffer(gl.FRAMEBUFFER, gl.createFramebuffer());
      const at = []; for (let i = 0; i < 4; i++) { const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texStorage2D(gl.TEXTURE_2D, 1, gl.RGBA32F, w, h); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0 + i, gl.TEXTURE_2D, t, 0); at.push(gl.COLOR_ATTACHMENT0 + i); }
      gl.drawBuffers(at); gl.viewport(0, 0, w, h); gl.uniform2f(gl.getUniformLocation(p, 'uRes'), w, h); gl.uniform1f(gl.getUniformLocation(p, 'uT'), t);
      gl.enable(gl.SCISSOR_TEST); // a strisce, cosi' il driver software non va in timeout
      for (let y = 0; y < h; y += 32) { gl.scissor(0, y, w, 32); gl.drawArrays(gl.TRIANGLES, 0, 3); gl.finish(); }
      const out = [];
      for (const a of at) { gl.readBuffer(a); const f = new Float32Array(w * h * 4); gl.readPixels(0, 0, w, h, gl.RGBA, gl.FLOAT, f); const u = new Uint8Array(f.buffer); let s = ''; for (let i = 0; i < u.length; i += 32768) s += String.fromCharCode.apply(null, u.subarray(i, i + 32768)); out.push(btoa(s)); }
      if (gl.getError()) throw new Error('errore gl'); gl.getExtension('WEBGL_lose_context').loseContext(); return out;
    }, { w: j.w, h: j.h, fs: j.fs, t: j.t || 0 });
    fs.writeFileSync(j.out, Buffer.concat(r.map(x => Buffer.from(x, 'base64'))));
  }
  await b.close();
})().catch(e => { console.error(String(e.message || e).slice(0, 3000)); process.exit(1); });
