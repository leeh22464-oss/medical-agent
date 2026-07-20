/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{vue,js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        primary: { 500: '#0ea5e9', 600: '#0284c7' },
        medical: { blue: '#3B82F6', green: '#10B981', purple: '#8B5CF6' }
      }
    },
  },
}
