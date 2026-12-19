import { describe, expect, it } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import App from './App';
import { findMissingTranslations } from './i18n/translations';

describe('Translations completeness', () => {
  it('has zero missing translation keys in English, Hindi, and Marathi', () => {
    const missing = findMissingTranslations();
    expect(missing.en).toEqual([]);
    expect(missing.hi).toEqual([]);
    expect(missing.mr).toEqual([]);
  });
});

describe('App language switching and navigation', () => {
  it('switches cleanly between English, Hindi, and Marathi without reload', () => {
    render(<App />);
    expect(screen.getAllByText(/Livestock Heat Stress Advisory/i).length).toBeGreaterThan(0);

    fireEvent.click(screen.getByRole('button', { name: 'हिंदी' }));
    expect(screen.getAllByText(/पशुधन हीट स्ट्रेस सलाहकार/i).length).toBeGreaterThan(0);

    fireEvent.click(screen.getByRole('button', { name: 'मराठी' }));
    expect(screen.getAllByText(/पशुधन उष्णता ताण सल्लागार/i).length).toBeGreaterThan(0);

    fireEvent.click(screen.getByRole('button', { name: 'EN' }));
    expect(screen.getAllByText(/Livestock Heat Stress Advisory/i).length).toBeGreaterThan(0);
  });
});
