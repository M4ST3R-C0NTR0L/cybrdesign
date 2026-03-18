import fs from 'fs';
import path from 'path';
import type { PreviewOptions } from '../types/index.js';
import { logger } from '../utils/logger.js';
import { openInBrowser } from '../utils/github.js';
import chalk from 'chalk';

export async function previewCommand(options: PreviewOptions): Promise<void> {
  logger.section('Generating Design System Preview');
  
  const spinner = logger.spinner('Creating HTML preview...');
  spinner.start();
  
  try {
    const html = generatePreviewHtml();
    
    fs.writeFileSync(options.output, html);
    
    spinner.succeed(`Preview generated: ${chalk.cyan(options.output)}`);
    
    if (options.open) {
      const absolutePath = path.resolve(options.output);
      const fileUrl = `file://${absolutePath}`;
      
      logger.info('Opening in browser...');
      await openInBrowser(fileUrl);
    }
    
    logger.blank();
    logger.success('Preview ready!');
    logger.info(`File: ${chalk.dim(path.resolve(options.output))}`);
    
    if (!options.open) {
      logger.info(`Open with: ${chalk.cyan(`open ${options.output}`)}`);
    }
    
  } catch (error) {
    spinner.fail('Preview generation failed');
    throw error;
  }
}

function generatePreviewHtml(): string {
  return `<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>CybrDesign - Design System Preview</title>
  <style>
    * {
      margin: 0;
      padding: 0;
      box-sizing: border-box;
    }
    
    :root {
      --color-primary-50: #f0f9ff;
      --color-primary-100: #e0f2fe;
      --color-primary-200: #bae6fd;
      --color-primary-300: #7dd3fc;
      --color-primary-400: #38bdf8;
      --color-primary-500: #0ea5e9;
      --color-primary-600: #0284c7;
      --color-primary-700: #0369a1;
      --color-primary-800: #075985;
      --color-primary-900: #0c4a6e;
      --color-primary-950: #082f49;
      
      --color-gray-50: #f9fafb;
      --color-gray-100: #f3f4f6;
      --color-gray-200: #e5e7eb;
      --color-gray-300: #d1d5db;
      --color-gray-400: #9ca3af;
      --color-gray-500: #6b7280;
      --color-gray-600: #4b5563;
      --color-gray-700: #374151;
      --color-gray-800: #1f2937;
      --color-gray-900: #111827;
      
      --font-sans: 'Inter', system-ui, -apple-system, sans-serif;
      --font-mono: 'JetBrains Mono', 'Fira Code', monospace;
      
      --radius-md: 0.5rem;
      --radius-lg: 0.75rem;
      --shadow-lg: 0 10px 15px -3px rgba(0, 0, 0, 0.1);
    }
    
    body {
      font-family: var(--font-sans);
      background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
      color: #f8fafc;
      min-height: 100vh;
      line-height: 1.6;
    }
    
    .container {
      max-width: 1400px;
      margin: 0 auto;
      padding: 2rem;
    }
    
    header {
      text-align: center;
      padding: 3rem 0;
      border-bottom: 1px solid rgba(255,255,255,0.1);
      margin-bottom: 3rem;
    }
    
    .logo {
      font-size: 3rem;
      font-weight: 800;
      background: linear-gradient(135deg, #0ea5e9 0%, #8b5cf6 100%);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
      background-clip: text;
      margin-bottom: 0.5rem;
    }
    
    .tagline {
      color: #94a3b8;
      font-size: 1.125rem;
    }
    
    .grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
      gap: 2rem;
      margin-bottom: 3rem;
    }
    
    .section {
      background: rgba(255,255,255,0.03);
      border: 1px solid rgba(255,255,255,0.1);
      border-radius: var(--radius-lg);
      padding: 1.5rem;
      backdrop-filter: blur(10px);
    }
    
    .section-title {
      font-size: 1.25rem;
      font-weight: 600;
      margin-bottom: 1.5rem;
      color: #f1f5f9;
      display: flex;
      align-items: center;
      gap: 0.5rem;
    }
    
    /* Colors */
    .color-grid {
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(80px, 1fr));
      gap: 0.75rem;
    }
    
    .color-item {
      aspect-ratio: 1;
      border-radius: var(--radius-md);
      cursor: pointer;
      position: relative;
      transition: transform 0.2s, box-shadow 0.2s;
      border: 2px solid transparent;
    }
    
    .color-item:hover {
      transform: scale(1.05);
      box-shadow: var(--shadow-lg);
      border-color: rgba(255,255,255,0.3);
    }
    
    .color-item .label {
      position: absolute;
      bottom: 4px;
      left: 4px;
      right: 4px;
      font-size: 0.625rem;
      font-family: var(--font-mono);
      font-weight: 600;
      text-align: center;
      padding: 2px 4px;
      border-radius: 3px;
      background: rgba(0,0,0,0.5);
      color: white;
      opacity: 0;
      transition: opacity 0.2s;
    }
    
    .color-item:hover .label {
      opacity: 1;
    }
    
    /* Typography */
    .type-scale {
      display: flex;
      flex-direction: column;
      gap: 1rem;
    }
    
    .type-item {
      display: flex;
      align-items: baseline;
      gap: 1rem;
      padding: 0.75rem;
      background: rgba(255,255,255,0.02);
      border-radius: var(--radius-md);
    }
    
    .type-name {
      font-family: var(--font-mono);
      font-size: 0.75rem;
      color: #64748b;
      min-width: 60px;
    }
    
    .type-preview {
      color: #e2e8f0;
      flex: 1;
    }
    
    .type-meta {
      font-size: 0.75rem;
      color: #64748b;
    }
    
    /* Spacing */
    .spacing-scale {
      display: flex;
      flex-direction: column;
      gap: 0.75rem;
    }
    
    .spacing-item {
      display: flex;
      align-items: center;
      gap: 1rem;
    }
    
    .spacing-name {
      font-family: var(--font-mono);
      font-size: 0.75rem;
      color: #64748b;
      min-width: 40px;
    }
    
    .spacing-visual {
      background: linear-gradient(90deg, #0ea5e9 0%, #8b5cf6 100%);
      height: 24px;
      border-radius: 3px;
      min-width: 4px;
    }
    
    .spacing-value {
      font-size: 0.75rem;
      color: #94a3b8;
    }
    
    /* Shadows */
    .shadow-grid {
      display: grid;
      grid-template-columns: repeat(2, 1fr);
      gap: 1rem;
    }
    
    .shadow-item {
      aspect-ratio: 2;
      background: rgba(255,255,255,0.05);
      border-radius: var(--radius-md);
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 0.75rem;
      color: #64748b;
    }
    
    .shadow-sm { box-shadow: 0 1px 2px 0 rgba(0, 0, 0, 0.05); }
    .shadow-md { box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1); }
    .shadow-lg { box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1); }
    .shadow-xl { box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.1); }
    
    /* Components */
    .component-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
      gap: 1rem;
    }
    
    .btn {
      padding: 0.625rem 1.25rem;
      border-radius: var(--radius-md);
      border: none;
      font-weight: 500;
      cursor: pointer;
      transition: all 0.2s;
      font-size: 0.875rem;
    }
    
    .btn-primary {
      background: linear-gradient(135deg, #0ea5e9 0%, #0284c7 100%);
      color: white;
    }
    
    .btn-secondary {
      background: rgba(255,255,255,0.1);
      color: #e2e8f0;
    }
    
    .btn-outline {
      background: transparent;
      border: 1px solid rgba(255,255,255,0.2);
      color: #e2e8f0;
    }
    
    .btn:hover {
      transform: translateY(-1px);
      box-shadow: var(--shadow-lg);
    }
    
    .input {
      padding: 0.625rem 0.875rem;
      border-radius: var(--radius-md);
      border: 1px solid rgba(255,255,255,0.1);
      background: rgba(255,255,255,0.05);
      color: #e2e8f0;
      font-size: 0.875rem;
      width: 100%;
    }
    
    .input::placeholder {
      color: #64748b;
    }
    
    .card {
      background: rgba(255,255,255,0.03);
      border: 1px solid rgba(255,255,255,0.1);
      border-radius: var(--radius-lg);
      padding: 1rem;
    }
    
    .card-title {
      font-weight: 600;
      margin-bottom: 0.5rem;
      color: #f1f5f9;
    }
    
    .card-text {
      font-size: 0.875rem;
      color: #94a3b8;
    }
    
    /* Animations */
    @keyframes fadeIn {
      from { opacity: 0; transform: translateY(10px); }
      to { opacity: 1; transform: translateY(0); }
    }
    
    .animate-in {
      animation: fadeIn 0.5s ease-out;
    }
    
    .full-width {
      grid-column: 1 / -1;
    }
    
    footer {
      text-align: center;
      padding: 3rem;
      color: #64748b;
      font-size: 0.875rem;
      border-top: 1px solid rgba(255,255,255,0.1);
      margin-top: 3rem;
    }
    
    .badge {
      display: inline-block;
      padding: 0.25rem 0.75rem;
      background: rgba(14, 165, 233, 0.2);
      color: #38bdf8;
      border-radius: 9999px;
      font-size: 0.75rem;
      font-weight: 500;
      margin-left: 0.5rem;
    }
    
    @media (max-width: 768px) {
      .container {
        padding: 1rem;
      }
      
      .logo {
        font-size: 2rem;
      }
      
      .grid {
        grid-template-columns: 1fr;
      }
      
      .color-grid {
        grid-template-columns: repeat(auto-fill, minmax(60px, 1fr));
      }
    }
  </style>
</head>
<body>
  <div class="container">
    <header class="animate-in">
      <div class="logo">⚡ CybrDesign</div>
      <p class="tagline">AI-powered design system by Cybrflux</p>
    </header>
    
    <div class="grid">
      <!-- Primary Colors -->
      <div class="section full-width animate-in">
        <h2 class="section-title">
          🎨 Primary Palette
          <span class="badge">500+ combinations</span>
        </h2>
        <div class="color-grid">
          <div class="color-item" style="background: #f0f9ff"><span class="label">50</span></div>
          <div class="color-item" style="background: #e0f2fe"><span class="label">100</span></div>
          <div class="color-item" style="background: #bae6fd"><span class="label">200</span></div>
          <div class="color-item" style="background: #7dd3fc"><span class="label">300</span></div>
          <div class="color-item" style="background: #38bdf8"><span class="label">400</span></div>
          <div class="color-item" style="background: #0ea5e9"><span class="label">500</span></div>
          <div class="color-item" style="background: #0284c7"><span class="label">600</span></div>
          <div class="color-item" style="background: #0369a1"><span class="label">700</span></div>
          <div class="color-item" style="background: #075985"><span class="label">800</span></div>
          <div class="color-item" style="background: #0c4a6e"><span class="label">900</span></div>
          <div class="color-item" style="background: #082f49"><span class="label">950</span></div>
        </div>
      </div>
      
      <!-- Gray Scale -->
      <div class="section animate-in">
        <h2 class="section-title">⬜ Neutral Grays</h2>
        <div class="color-grid">
          <div class="color-item" style="background: #f9fafb"><span class="label">50</span></div>
          <div class="color-item" style="background: #f3f4f6"><span class="label">100</span></div>
          <div class="color-item" style="background: #e5e7eb"><span class="label">200</span></div>
          <div class="color-item" style="background: #d1d5db"><span class="label">300</span></div>
          <div class="color-item" style="background: #9ca3af"><span class="label">400</span></div>
          <div class="color-item" style="background: #6b7280"><span class="label">500</span></div>
          <div class="color-item" style="background: #4b5563"><span class="label">600</span></div>
          <div class="color-item" style="background: #374151"><span class="label">700</span></div>
          <div class="color-item" style="background: #1f2937"><span class="label">800</span></div>
          <div class="color-item" style="background: #111827"><span class="label">900</span></div>
        </div>
      </div>
      
      <!-- Typography -->
      <div class="section animate-in">
        <h2 class="section-title">✍️ Typography</h2>
        <div class="type-scale">
          <div class="type-item">
            <span class="type-name">xs</span>
            <span class="type-preview" style="font-size: 0.75rem">The quick brown fox</span>
            <span class="type-meta">12px / 16px</span>
          </div>
          <div class="type-item">
            <span class="type-name">sm</span>
            <span class="type-preview" style="font-size: 0.875rem">The quick brown fox</span>
            <span class="type-meta">14px / 20px</span>
          </div>
          <div class="type-item">
            <span class="type-name">base</span>
            <span class="type-preview" style="font-size: 1rem">The quick brown fox</span>
            <span class="type-meta">16px / 24px</span>
          </div>
          <div class="type-item">
            <span class="type-name">lg</span>
            <span class="type-preview" style="font-size: 1.125rem">The quick brown fox</span>
            <span class="type-meta">18px / 28px</span>
          </div>
          <div class="type-item">
            <span class="type-name">xl</span>
            <span class="type-preview" style="font-size: 1.25rem">The quick brown fox</span>
            <span class="type-meta">20px / 28px</span>
          </div>
        </div>
      </div>
      
      <!-- Spacing -->
      <div class="section animate-in">
        <h2 class="section-title">📐 Spacing Scale</h2>
        <div class="spacing-scale">
          <div class="spacing-item">
            <span class="spacing-name">1</span>
            <div class="spacing-visual" style="width: 4px"></div>
            <span class="spacing-value">4px</span>
          </div>
          <div class="spacing-item">
            <span class="spacing-name">2</span>
            <div class="spacing-visual" style="width: 8px"></div>
            <span class="spacing-value">8px</span>
          </div>
          <div class="spacing-item">
            <span class="spacing-name">4</span>
            <div class="spacing-visual" style="width: 16px"></div>
            <span class="spacing-value">16px</span>
          </div>
          <div class="spacing-item">
            <span class="spacing-name">6</span>
            <div class="spacing-visual" style="width: 24px"></div>
            <span class="spacing-value">24px</span>
          </div>
          <div class="spacing-item">
            <span class="spacing-name">8</span>
            <div class="spacing-visual" style="width: 32px"></div>
            <span class="spacing-value">32px</span>
          </div>
          <div class="spacing-item">
            <span class="spacing-name">12</span>
            <div class="spacing-visual" style="width: 48px"></div>
            <span class="spacing-value">48px</span>
          </div>
        </div>
      </div>
      
      <!-- Shadows -->
      <div class="section animate-in">
        <h2 class="section-title">🌑 Shadows</h2>
        <div class="shadow-grid">
          <div class="shadow-item shadow-sm">sm</div>
          <div class="shadow-item shadow-md">md</div>
          <div class="shadow-item shadow-lg">lg</div>
          <div class="shadow-item shadow-xl">xl</div>
        </div>
      </div>
      
      <!-- Components -->
      <div class="section full-width animate-in">
        <h2 class="section-title">🧩 Components</h2>
        <div class="component-grid">
          <button class="btn btn-primary">Primary Button</button>
          <button class="btn btn-secondary">Secondary</button>
          <button class="btn btn-outline">Outline</button>
          <input class="input" placeholder="Input field..." />
          <div class="card">
            <div class="card-title">Card Title</div>
            <div class="card-text">Card content with supporting text</div>
          </div>
        </div>
      </div>
    </div>
    
    <footer>
      <p>Generated by <strong>CybrDesign CLI</strong> v1.0.0</p>
      <p style="margin-top: 0.5rem;">Made with ⚡ by Cybrflux</p>
    </footer>
  </div>
  
  <script>
    // Copy color values on click
    document.querySelectorAll('.color-item').forEach(item => {
      item.addEventListener('click', () => {
        const bg = item.style.background;
        navigator.clipboard.writeText(bg);
        
        const label = item.querySelector('.label');
        const originalText = label.textContent;
        label.textContent = 'Copied!';
        setTimeout(() => {
          label.textContent = originalText;
        }, 1000);
      });
    });
    
    // Stagger animation
    document.querySelectorAll('.animate-in').forEach((el, i) => {
      el.style.animationDelay = \`\${i * 0.1}s\`;
    });
  </script>
</body>
</html>`;
}
