/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,jsx}'],
  darkMode: 'class',
  theme: {
    extend: {
      colors: {
        mdni: {
          celeste: '#00A8E8',
          'celeste-light': '#4DC4F0',
          camel: '#C9A227',
          'camel-light': '#D4B896',
          naranja: '#E85D04',
          'naranja-light': '#F48C06',
          verde: '#2D6A4F',
          'verde-light': '#40916C',
          navy: '#1B2838',
          'navy-light': '#243447',
          'navy-dark': '#0F1923',
          surface: '#F0F7FA',
        },
        risk: {
          alto: '#E85D04',
          'alto-bg': '#FFF4ED',
          medio: '#C9A227',
          'medio-bg': '#FBF6EA',
          bajo: '#2D6A4F',
          'bajo-bg': '#E8F5EE',
        },
      },
      fontFamily: {
        sans: ['Segoe UI', 'system-ui', '-apple-system', 'sans-serif'],
      },
      boxShadow: {
        card: '0 1px 3px rgba(27, 40, 56, 0.08), 0 4px 12px rgba(27, 40, 56, 0.04)',
        sidebar: '4px 0 24px rgba(27, 40, 56, 0.12)',
        glow: '0 0 40px rgba(0, 168, 232, 0.15)',
      },
      animation: {
        'float-slow': 'float 8s ease-in-out infinite',
        'float-delay': 'float 10s ease-in-out 2s infinite',
      },
      keyframes: {
        float: {
          '0%, 100%': { transform: 'translateY(0px)' },
          '50%': { transform: 'translateY(-12px)' },
        },
      },
    },
  },
  plugins: [],
};
