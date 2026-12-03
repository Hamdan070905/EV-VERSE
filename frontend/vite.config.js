import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  build: {
    modulePreload: {
      resolveDependencies(filename, deps, { hostId, hostType }) {
        // If preloading for the initial HTML host, do not preload vendor-recharts.
        // It will be dynamically fetched on-demand when AnalyticsDashboard is loaded.
        if (hostType === 'html') {
          return deps.filter((dep) => !dep.includes('vendor-recharts'));
        }
        return deps;
      }
    },
    rollupOptions: {
      output: {
        manualChunks(id) {
          if (id.includes('node_modules')) {
            if (id.includes('three') || id.includes('@react-three')) {
              return 'vendor-three';
            }
            if (id.includes('recharts')) {
              return 'vendor-recharts';
            }
            if (id.includes('lucide-react')) {
              return 'vendor-lucide';
            }
          }
        }
      }
    }
  }
})
