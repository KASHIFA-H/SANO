/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        burgundy: {
          50: '#fdf2f5',
          100: '#fbe5ec',
          200: '#f6cfe0',
          300: '#efa8c9',
          400: '#e874ab',
          500: '#d9438b',
          600: '#c41f6e',
          700: '#a01555',
          800: '#841346',
          900: '#6d113c',
          950: '#420a23',
        }
      },
      fontFamily: {
        sans: ['"Times New Roman"', 'Times', 'serif'],
      },
      boxShadow: {
        'burgundy': '0 10px 30px rgba(212, 31, 110, 0.2)',
        'burgundy-lg': '0 20px 40px rgba(212, 31, 110, 0.3)',
      }
    },
  },
  plugins: [],
}
