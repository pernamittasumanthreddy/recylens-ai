/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        forest: {
          950: '#0D1B15',
          900: '#12261E',
          800: '#173127',
          700: '#224334',
          600: '#2F5B47',
          500: '#3E735A',
        },
        ivory: {
          50: '#FBF9F4',
          100: '#F6F2E9',
          200: '#EFE9DC',
          300: '#E6DEC9',
        },
        paper: {
          200: '#DFD6C0',
          300: '#CFC4A9',
        },
        sage: {
          100: '#E7ECE6',
          200: '#D4DDD3',
          400: '#93A595',
          600: '#5D7061',
          700: '#455549',
        },
        charcoal: {
          950: '#111412',
          900: '#171B19',
          800: '#252B27',
          700: '#373F3B',
        },
        copper: {
          400: '#D28F64',
          500: '#B8734A',
          600: '#985B38',
        },
        limepulse: {
          300: '#CCF07C',
          400: '#B7DF5E',
          500: '#96C23D',
        },
      },
      fontFamily: {
        display: ['Georgia', '"Iowan Old Style"', '"Palatino Linotype"', 'serif'],
        sans: ['"Segoe UI"', 'system-ui', '-apple-system', 'BlinkMacSystemFont', 'sans-serif'],
        mono: ['"Cascadia Code"', '"JetBrains Mono"', 'ui-monospace', 'SFMono-Regular', 'monospace'],
      },
      boxShadow: {
        lab: '0 18px 48px -20px rgba(18, 38, 30, 0.22)',
        subtle: '0 2px 10px -4px rgba(18, 38, 30, 0.12)',
      },
    },
  },
  plugins: [],
};
