<<<<<<< HEAD
=======

>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
export default {
  darkMode: 'class',
  content: ['./index.html', './src/**/*.{js,jsx}'],
  theme: {
    extend: {
      colors: {
        navy: {
          50: '#f3f6fb', 100: '#e4ebf6', 200: '#c6d5ea', 300: '#97b2d6',
          400: '#6188bd', 500: '#3f69a4', 600: '#2e5189', 700: '#26426e',
          800: '#1b2d4d', 900: '#111f38', 950: '#0a1424',
        },
        electric: {
          50: '#eff6ff', 100: '#dbeafe', 200: '#bfdbfe', 300: '#93c5fd',
          400: '#60a5fa', 500: '#3b82f6', 600: '#2563eb', 700: '#1d4ed8',
          800: '#1e40af', 900: '#1e3a8a',
        },
        cyanx: {
          300: '#67e8f9', 400: '#22d3ee', 500: '#06b6d4', 600: '#0891b2',
        },
      },
      fontFamily: {
        sans: ['Inter', 'ui-sans-serif', 'system-ui', 'Hind Siliguri', 'Noto Sans Bengali', 'sans-serif'],
        bangla: ['Hind Siliguri', 'Noto Sans Bengali', 'sans-serif'],
        mono: ['ui-monospace', 'SFMono-Regular', 'Menlo', 'monospace'],
      },
      boxShadow: {
        card: '0 1px 2px 0 rgb(16 24 40 / 0.04), 0 4px 16px -4px rgb(16 24 40 / 0.08)',
        lift: '0 8px 30px -8px rgb(16 24 40 / 0.18)',
      },
      keyframes: {
        'fade-up': { '0%': { opacity: 0, transform: 'translateY(6px)' }, '100%': { opacity: 1, transform: 'none' } },
        'fade-in': { '0%': { opacity: 0 }, '100%': { opacity: 1 } },
        blink: { '0%,80%,100%': { opacity: 0.25 }, '40%': { opacity: 1 } },
        grow: { '0%': { width: '0%' }, '100%': { width: 'var(--bar-w)' } },
      },
      animation: {
        'fade-up': 'fade-up .28s cubic-bezier(.22,.9,.3,1) both',
        'fade-in': 'fade-in .2s ease both',
        blink: 'blink 1.2s infinite',
        grow: 'grow .7s cubic-bezier(.22,.9,.3,1) both',
      },
    },
  },
  plugins: [],
}
