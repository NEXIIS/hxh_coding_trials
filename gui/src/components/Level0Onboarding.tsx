/** Level 0 Onboarding - License Photo, Nen Type, First Applicant */

import { useEffect, useRef, useState } from 'react';
import { store } from '../utils/state';
import { callApi } from '../utils/api';
import { licenseReveal, onboardingNenTypeReveal, onboardingStepTransition } from '../animation/hxh';
import { DESIGN_TOKENS } from '../animation/tokens';

const NEN_TYPES = [
  { id: 'enhancement', label: 'ENHANCEMENT', desc: 'Simple, powerful, direct. Strengthen body and objects.', color: DESIGN_TOKENS.colors.nenRed },
  { id: 'emission', label: 'EMISSION', desc: 'Project aura away from body. Ranged attacks.', color: DESIGN_TOKENS.colors.nenGold },
  { id: 'manipulation', label: 'MANIPULATION', desc: 'Control living or non-living things. Puppeteer.', color: DESIGN_TOKENS.colors.nenBlue },
  { id: 'transmutation', label: 'TRANSMUTATION', desc: 'Change aura properties. Mimic electricity, fire, etc.', color: DESIGN_TOKENS.colors.nenPurple },
  { id: 'conjuration', label: 'CONJURATION', desc: 'Create physical objects from aura. Weapons, tools.', color: DESIGN_TOKENS.colors.nenGreen },
  { id: 'specialization', label: 'SPECIALIZATION', desc: 'Unique, rare abilities. Defy categorization.', color: DESIGN_TOKENS.colors.muted },
];

const STEPS = [
  { id: 0, title: 'LICENSE PHOTO', subtitle: 'Register for the Hunter Exam' },
  { id: 1, title: 'NEN TYPE', subtitle: 'Discover your aura nature' },
  { id: 2, title: 'FIRST APPLICANT', subtitle: 'Complete Trial 1: Roll Call' },
];

export function Level0Onboarding(): JSX.Element {
  const [step, setStep] = useState(0);
  const [nenType, setNenType] = useState<string | null>(null);
  const [animating, setAnimating] = useState(false);
  const [licensePhotoTaken, setLicensePhotoTaken] = useState(false);
  const [complete, setComplete] = useState(false);
  const stepRefs = [
    useRef<HTMLDivElement>(null),
    useRef<HTMLDivElement>(null),
    useRef<HTMLDivElement>(null),
  ];

  const onboarding = store.getState().onboardingStep;
  const onboardingCompleted = store.getState().onboardingCompleted;

  useEffect(() => {
    setStep(onboarding);
    setNenType(store.getState().onboardingNenType);
  }, [onboarding, onboardingCompleted]);

  const handleNext = async () => {
    if (animating) return;
    setAnimating(true);

    if (step === 0) {
      // License photo taken
      setLicensePhotoTaken(true);
      await licenseReveal({ element: stepRefs[0].current!, onComplete: () => {} });
      await onboardingStepTransition(stepRefs[0].current!, stepRefs[1].current!, 'forward');
      store.setState({ onboardingStep: 1 });
      setStep(1);
    } else if (step === 1 && nenType) {
      // Nen type selected
      await onboardingNenTypeReveal(stepRefs[1].current!, nenType);
      await onboardingStepTransition(stepRefs[1].current!, stepRefs[2].current!, 'forward');
      store.setState({ onboardingStep: 2 });
      setStep(2);
    } else if (step === 2) {
      // Complete onboarding
      store.setState({ onboardingCompleted: true, onboardingStep: 3 });
      setComplete(true);
    }
    setAnimating(false);
  };

  const handleBack = async () => {
    if (animating) return;
    setAnimating(true);

    if (step === 1) {
      await onboardingStepTransition(stepRefs[1].current!, stepRefs[0].current!, 'backward');
      store.setState({ onboardingStep: 0 });
      setStep(0);
    } else if (step === 2) {
      await onboardingStepTransition(stepRefs[2].current!, stepRefs[1].current!, 'backward');
      store.setState({ onboardingStep: 1 });
      setStep(1);
    }
    setAnimating(false);
  };

  const selectNenType = (type: string) => {
    setNenType(type);
    store.setState({ onboardingNenType: type });
  };

  if (complete || onboardingCompleted) {
    return <div />;
  }

  return (
    <div id="onboarding-overlay" className="onboarding-overlay">
      <div className="onboarding-container">
        {/* Progress indicators */}
        <div className="onboarding-progress">
          {STEPS.map((s, i) => (
            <div key={s.id} className={`progress-step ${i < step ? 'completed' : ''} ${i === step ? 'active' : ''}`}>
              <div className="step-marker">{i + 1}</div>
              <div className="step-label">{s.title}</div>
            </div>
          ))}
        </div>

        {/* Step 0: License Photo */}
        <div ref={stepRefs[0]} className={`onboarding-step ${step === 0 ? 'active' : step > 0 ? 'exited' : 'entered'}`}>
          <div className="step-title">
            <h2>STEP 1 OF 3</h2>
            <h1>{STEPS[0].title}</h1>
            <p>{STEPS[0].subtitle}</p>
          </div>
          <div className="license-photo-area">
            <div className="license-frame">
              {!licensePhotoTaken ? (
                <div className="camera-placeholder">
                  <div className="camera-icon">📷</div>
                  <p>Click to capture your License Photo</p>
                </div>
              ) : (
                <div className="license-preview">
                  <div className="license-card">
                    <div className="license-header">HUNTER ASSOCIATION</div>
                    <div className="license-stars">★★★</div>
                    <div className="license-id">ID: {Math.floor(Math.random() * 1000000).toString().padStart(6, '0')}</div>
                    <div className="license-status">EXAMINEE</div>
                  </div>
                </div>
              )}
            </div>
            {!licensePhotoTaken ? (
              <button className="hxh-button primary" onClick={() => { setLicensePhotoTaken(true); }}>
                CAPTURE PHOTO
              </button>
            ) : (
              <button className="hxh-button primary" onClick={handleNext} disabled={animating}>
                {animating ? 'PROCESSING...' : 'CONTINUE'}
              </button>
            )}
          </div>
        </div>

        {/* Step 1: Nen Type */}
        <div ref={stepRefs[1]} className={`onboarding-step ${step === 1 ? 'active' : step > 1 ? 'exited' : step < 1 ? 'entered' : ''}`}>
          <div className="step-title">
            <h2>STEP 2 OF 3</h2>
            <h1>{STEPS[1].title}</h1>
            <p>{STEPS[1].subtitle}</p>
          </div>
          <div className="nen-type-selector">
            <div className="water-divination">
              <div className="water-bowl">
                <div className="water"></div>
                <div className="leaf"></div>
              </div>
              <p className="divination-text">Place your hands around the water. Observe the leaf's reaction...</p>
            </div>
            <div className="nen-types-grid">
              {NEN_TYPES.map(type => (
                <button
                  key={type.id}
                  className={`nen-type-card ${nenType === type.id ? 'selected' : ''}`}
                  onClick={() => selectNenType(type.id)}
                  style={{ borderColor: type.color } as React.CSSProperties}
                >
                  <div className="type-label" style={{ color: type.color } as React.CSSProperties}>{type.label}</div>
                  <div className="type-desc">{type.desc}</div>
                </button>
              ))}
            </div>
            <button
              className="hxh-button primary"
              onClick={handleNext}
              disabled={!nenType || animating}
            >
              {animating ? 'AWAKENING...' : 'CONFIRM TYPE'}
            </button>
          </div>
        </div>

        {/* Step 2: First Applicant */}
        <div ref={stepRefs[2]} className={`onboarding-step ${step === 2 ? 'active' : step < 2 ? 'entered' : ''}`}>
          <div className="step-title">
            <h2>STEP 3 OF 3</h2>
            <h1>{STEPS[2].title}</h1>
            <p>{STEPS[2].subtitle}</p>
          </div>
          <div className="first-applicant">
            <div className="examiner-card">
              <div className="examiner-avatar">👁️</div>
              <div className="examiner-name">SATOTZ</div>
              <div className="examiner-title">Hunter Exam Examiner</div>
            </div>
            <div className="examiner-speech">
              <p>"Welcome to the 287th Hunter Exam.</p>
              <p>Your first trial is simple: announce yourself.</p>
              <p>Print exactly: <code>Hunter Exam: Applicant Accepted</code></p>
              <p>Do this, and you're officially an applicant."</p>
            </div>
            <button
              className="hxh-button primary"
              onClick={handleNext}
              disabled={animating}
            >
              {animating ? 'ENTERING...' : 'BEGIN TRIAL 1'}
            </button>
          </div>
        </div>

        {/* Back button */}
        {step > 0 && (
          <button className="hxh-button secondary onboarding-back" onClick={handleBack} disabled={animating}>
            ← BACK
          </button>
        )}
      </div>
    </div>
  );
}