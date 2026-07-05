// Explicitly declare side-effect style asset modules for TypeScript linting engines
declare module '*.css' {
  const content: { [className: string]: string };
  export default content;
}

// Global declaration definitions for image vectors if referenced in components
declare module '*.png';
declare module '*.jpg';
declare module '*.jpeg';
declare module '*.svg';