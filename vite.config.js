import { defineConfig } from 'vite';
// relative base: the build runs from any folder (GitHub Pages, artifact page, file server)
export default defineConfig({
  base: './',
  server: { host: '127.0.0.1', port: 5173, strictPort: true, hmr: false },
  build: { target: 'es2022', cssCodeSplit: false, rollupOptions: { output: { inlineDynamicImports: true } }, assetsInlineLimit: 0, chunkSizeWarningLimit: 1500 },
});
