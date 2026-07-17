# Important Files — eunoia-platform

_Generated: 2026-07-16 00:02 UTC_

## `package.json`

- **Size:** 1.6 KB
- **Lines:** 60

```json
{
  "name": "eunoia-intelligence-web",
  "version": "0.1.0",
  "private": true,
  "scripts": {
    "dev": "next dev",
    "build": "next build",
    "postinstall": "prisma generate",
    "start": "next start",
    "lint": "next lint",
    "typecheck": "tsc --noEmit",
    "test": "vitest run"
  },
  "dependencies": {
    "@prisma/client": "^6.6.0",
    "@radix-ui/react-dialog": "^1.1.6",
    "@radix-ui/react-dropdown-menu": "^2.1.6",
    "@radix-ui/react-label": "^2.1.2",
    "@radix-ui/react-progress": "^1.1.2",
    "@radix-ui/react-scroll-area": "^1.2.3",
    "@radix-ui/react-select": "^2.1.6",
    "@radix-ui/react-separator": "^1.1.2",
    "@radix-ui/react-slot": "^1.2.0",
    "@radix-ui/react-switch": "^1.2.6",
    "@radix-ui/react-tabs": "^1.1.3",
    "@radix-ui/react-tooltip": "^1.2.3",
    "@supabase/ssr": "^0.5.2",
    "@supabase/supabase-js": "^2.49.4",
    "@tailwindcss/postcss": "^4.3.0",
    "@upstash/ratelimit": "^2.0.5",
    "@upstash/redis": "^1.34.9",
    "ai": "^4.3.16",
    "class-variance-authority": "^0.7.1",
    "clsx": "^2.1.1",
    "framer-motion": "^12.40.0",
    "lucide-react": "^0.488.0",
    "next": "^16.2.6",
    "next-intl": "^4.1.0",
    "openai": "^4.96.2",
    "prisma": "^6.19.3",
    "react": "^19.0.0",
    "react-dom": "^19.0.0",
    "resend": "^6.12.4",
    "sonner": "^2.0.1",
    "tailwind-merge": "^3.2.0",
    "tailwindcss": "^4.1.4",
    "tw-animate-css": "^1.4.0",
    "zod": "^3.24.1"
  },
  "devDependencies": {
    "@types/node": "^22.14.1",
    "@types/react": "^19.1.0",
    "@types/react-dom": "^19.1.0",
    "eslint": "^9.24.0",
    "eslint-config-next": "15.3.0",
    "typescript": "^5.8.3",
    "vitest": "4.1.9"
  }
}

```

## `lib/research/acquisition/index.ts`

- **Size:** 0.3 KB
- **Lines:** 10

```ts
export * from './types'
export * from './quota'
export * from './search-provider'
export * from './source-collector'
export * from './normalizer'
export * from './ranker'
export * from './apollo-adapter'
export * from './ai-analysis'
export * from './research-service'

```

## `next.config.ts`

- **Size:** 0.4 KB
- **Lines:** 16

```ts
import type { NextConfig } from 'next'
import createNextIntlPlugin from 'next-intl/plugin'

const withNextIntl = createNextIntlPlugin('./i18n/request.ts')

const nextConfig: NextConfig = {
  serverExternalPackages: ['@prisma/client', 'prisma'],
  images: {
    remotePatterns: [
      { protocol: 'https', hostname: '**' },
    ],
  },
}

export default withNextIntl(nextConfig)

```

## `tsconfig.json`

- **Size:** 1.1 KB
- **Lines:** 66

```json
{
  "compilerOptions": {
    "lib": [
      "dom",
      "dom.iterable",
      "esnext"
    ],
    "allowJs": true,
    "skipLibCheck": true,
    "strict": true,
    "noEmit": true,
    "esModuleInterop": true,
    "module": "esnext",
    "moduleResolution": "bundler",
    "resolveJsonModule": true,
    "isolatedModules": true,
    "jsx": "react-jsx",
    "incremental": true,
    "plugins": [
      {
        "name": "next"
      }
    ],
    "paths": {
      "@/*": [
        "./*"
      ],
      "@/components/*": [
        "./components/*"
      ],
      "@/lib/*": [
        "./lib/*"
      ],
      "@/hooks/*": [
        "./hooks/*"
      ],
      "@/types/*": [
        "./types/*"
      ],
      "@core/*": [
        "./core/*"
      ],
      "@services/*": [
        "./services/*"
      ]
    },
    "baseUrl": ".",
    "target": "ES2017"
  },
  "include": [
    "next-env.d.ts",
    "**/*.ts",
    "**/*.tsx",
    ".next/types/**/*.ts",
    ".next/dev/types/**/*.ts"
  ],
  "exclude": [
    "node_modules",
    "services",
    "core",
    "vitest.config.ts",
    "**/*.test.ts",
    "**/*.test.tsx"
  ]
}

```

## `vercel.json`

- **Size:** 0.1 KB
- **Lines:** 6

```json
{
  "buildCommand": "npm install && npx prisma generate && npm run build",
  "outputDirectory": ".next",
  "framework": "nextjs"
}

```

## `vitest.config.ts`

- **Size:** 0.3 KB
- **Lines:** 16

```ts
import { defineConfig } from 'vitest/config'
import path from 'path'

export default defineConfig({
  test: {
    environment: 'node',
  },
  resolve: {
    alias: {
      '@/': path.resolve(__dirname, './') + '/',
      '@core/': path.resolve(__dirname, './core/') + '/',
      '@services/': path.resolve(__dirname, './services/') + '/',
    },
  },
})

```
