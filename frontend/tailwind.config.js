/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  darkMode: 'class',
  theme: {
    extend: {
      colors: {
        brand: {
          50: '#f2f8f4',
          100: '#e2f2e8',
          200: '#c5e4d2',
          500: '#2a7d4f',
          600: '#226941',
          700: '#1c5535',
          800: '#17301f',
        }
      },
      fontFamily: {
        serif: ['Fraunces', 'Georgia', 'serif'],
        sans: ['Figtree', 'system-ui', '-apple-system', 'sans-serif'],
      }
    },
  },
  plugins: [],
}
