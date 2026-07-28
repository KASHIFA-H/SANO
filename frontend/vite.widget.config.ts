import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import { resolve } from 'path';

export default defineConfig({
  plugins: [react()],
  build: {
    outDir: 'dist-widget',
    lib: {
      entry: resolve(__dirname, 'src/widget-entry.tsx'),
      name: 'Sano',
      formats: ['umd'],
      fileName: () => 'sano-widget.js'
    },
    rollupOptions: {
      // Do not externalize react since we want a standalone widget that can be embedded anywhere
      output: {
        assetFileNames: (assetInfo) => {
          if (assetInfo.name === 'style.css') return 'sano-widget.css';
          return assetInfo.name || 'sano-widget-[hash].css';
        },
      }
    }
  },
  define: {
    'process.env.NODE_ENV': '"production"'
  }
});
