import { defineConfig } from 'vite';
import preact from '@preact/preset-vite';
import { VitePWA } from 'vite-plugin-pwa';

export default defineConfig({
  base: './',
  plugins: [
    preact(),
    VitePWA({
      registerType: 'autoUpdate',
      workbox: {
        globPatterns: ['**/*.{js,css,html,webp,png,woff2}'],
        globIgnores: ['assets/wide-*', 'assets/*-{ext,vietnamese,math,symbols,extra}-*.woff2'],
        runtimeCaching: [{ urlPattern: /\/assets\/wide-/, handler: 'CacheFirst', options: { cacheName: 'wide' } }],
      },
      manifest: {
        name: 'Knit with Pip',
        short_name: 'Pip',
        description: 'Learn to knit with real yarn.',
        display: 'standalone',
        background_color: '#f9c3cd',
        theme_color: '#f9c3cd',
        icons: [
          { src: 'icon-192.png', sizes: '192x192', type: 'image/png' },
          { src: 'icon-512.png', sizes: '512x512', type: 'image/png' },
          { src: 'icon-mask.png', sizes: '512x512', type: 'image/png', purpose: 'maskable' },
        ],
      },
    }),
  ],
  build: {
    assetsInlineLimit: 0,
    rollupOptions: {
      output: {
        assetFileNames: (a) => (a.originalFileNames[0]?.includes('art/wide/') ? 'assets/wide-[name]-[hash][extname]' : 'assets/[name]-[hash][extname]'),
      },
    },
  },
});
