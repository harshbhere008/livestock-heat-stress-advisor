/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        forest: {
          700: '#2E7D32',
          800: '#1B5E20',
          50: '#E8F5E9',
        },
        cream: '#FAF7F0',
      },
    },
  },
  plugins: [],
};
