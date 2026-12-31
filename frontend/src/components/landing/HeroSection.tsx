import React, { useEffect, useRef } from 'react';
import { Link } from 'react-router-dom';
import { motion } from 'framer-motion';
import gsap from 'gsap';
import { ArrowRight, Compass, Cpu, Database, ShieldCheck } from 'lucide-react';
import heroLabImg from '../../assets/images/hero-lab.jpg';
import materialMetalsImg from '../../assets/images/material-metals.jpg';
import materialPlasticImg from '../../assets/images/material-plastic.jpg';
import materialPaperImg from '../../assets/images/material-paper.jpg';
import materialGlassImg from '../../assets/images/material-glass.jpg';
import materialEwasteImg from '../../assets/images/material-ewaste.jpg';
import { BrandLogo } from '../common/BrandLogo';

interface HeroStats {
  material_categories: number;
  total_assessments: number;
  total_estimated_value: number;
  total_weight_kg: number;
}

export const HeroSection: React.FC<{ stats: HeroStats | null }> = ({ stats }) => {
  const heroRef = useRef<HTMLDivElement>(null);
  const bgRef = useRef<HTMLImageElement>(null);

  useEffect(() => {
    const prefersReduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    if (prefersReduced || !heroRef.current) return;

    const ctx = gsap.context(() => {
      gsap.from('.hero-stagger', {
        y: 28,
        opacity: 0,
        duration: 0.85,
        stagger: 0.11,
        ease: 'power3.out',
        clearProps: 'transform',
      });
      if (bgRef.current) {
        gsap.to(bgRef.current, {
          scale: 1.07,
          duration: 18,
          ease: 'sine.inOut',
          repeat: -1,
          yoyo: true,
        });
      }
      gsap.to('.hero-float-chip', {
        y: -8,
        duration: 3.4,
        stagger: 0.5,
        ease: 'sine.inOut',
        repeat: -1,
        yoyo: true,
      });
    }, heroRef);

    return () => ctx.revert();
  }, []);

  return (
    <section
      ref={heroRef}
      className="relative min-h-[96vh] bg-forest-950 text-ivory-50 overflow-hidden flex flex-col justify-between"
    >
      {/* Full-bleed local recycling laboratory photograph */}
      <img
        ref={bgRef}
        src={heroLabImg}
        alt="Organized recyclable materials inside the RecycLens AI intelligence laboratory"
        className="absolute inset-0 h-full w-full object-cover object-right opacity-80"
        onError={(e) => {
          (e.currentTarget as HTMLImageElement).src = materialMetalsImg;
        }}
      />
      {/* Deep forest-green editorial scrim for razor-sharp headline readability */}
      <div className="absolute inset-0 bg-gradient-to-r from-forest-950 via-forest-950/90 to-forest-950/35" />
      <div className="absolute inset-0 bg-gradient-to-t from-forest-950 via-transparent to-forest-950/60" />
      <div className="absolute inset-0 lab-grid-dark opacity-45 pointer-events-none" />

      {/* Top Editorial Navigation */}
      <header className="relative z-20 max-w-7xl w-full mx-auto px-6 sm:px-10 pt-6 pb-4 flex items-center justify-between">
        <BrandLogo variant="light" />
        <nav className="hidden md:flex items-center gap-8 text-xs font-mono uppercase tracking-[0.18em] text-sage-200">
          <a href="#workflow" className="hover:text-limepulse-300 transition-colors">
            Pipeline
          </a>
          <a href="#atlas" className="hover:text-limepulse-300 transition-colors">
            Material Atlas
          </a>
          <a href="#laboratory" className="hover:text-limepulse-300 transition-colors">
            Intelligence
          </a>
        </nav>
        <div className="flex items-center gap-3">
          <Link
            to="/login"
            className="text-xs font-mono uppercase tracking-wider text-ivory-100 hover:text-limepulse-300 transition-colors px-3 py-2"
          >
            Sign In
          </Link>
          <Link
            to="/analyze"
            className="inline-flex items-center gap-2 bg-limepulse-400 text-forest-950 hover:bg-limepulse-300 transition-colors px-4 py-2 rounded-sm text-xs font-semibold uppercase tracking-wider"
          >
            Launch Lab <ArrowRight className="h-3.5 w-3.5" />
          </Link>
        </div>
      </header>

      {/* Main Split Editorial Hero */}
      <div className="relative z-10 max-w-7xl w-full mx-auto px-6 sm:px-10 py-14 lg:py-16 grid grid-cols-1 lg:grid-cols-12 gap-12 items-end">
        <div className="lg:col-span-7">
          <div className="hero-stagger inline-flex items-center gap-2.5 border border-limepulse-400/35 bg-forest-900/75 backdrop-blur-sm px-3.5 py-1.5 rounded-sm mb-7">
            <span className="h-2 w-2 rounded-full bg-limepulse-400 animate-pulse" />
            <span className="font-mono text-[10px] uppercase tracking-[0.22em] text-limepulse-300">
              Local Computer Vision &bull; Zero External APIs
            </span>
          </div>

          <h1 className="hero-stagger font-display text-5xl sm:text-6xl xl:text-[4.65rem] font-semibold leading-[1.03] tracking-tight text-ivory-50">
            Waste Has Value.
            <br />
            <span className="text-limepulse-300 italic font-normal">Discover It.</span>
          </h1>

          <p className="hero-stagger mt-7 text-base sm:text-lg text-sage-100/90 max-w-xl leading-relaxed font-light">
            Turn recyclable materials into measurable recovery value with intelligent material
            recognition, quality analysis, and AI-powered valuation.
          </p>

          <div className="hero-stagger mt-9 flex flex-wrap items-center gap-4">
            <Link
              to="/analyze"
              className="group inline-flex items-center gap-2.5 bg-copper-500 hover:bg-copper-400 text-ivory-50 px-7 py-4 rounded-sm text-sm font-semibold tracking-wide transition-all shadow-lab"
            >
              Analyze Material
              <ArrowRight className="h-4 w-4 transition-transform group-hover:translate-x-1" />
            </Link>
            <a
              href="#atlas"
              className="inline-flex items-center gap-2 border border-ivory-200/35 bg-forest-900/50 backdrop-blur-sm hover:bg-forest-800/80 text-ivory-100 px-6 py-4 rounded-sm text-sm font-medium tracking-wide transition-colors"
            >
              <Compass className="h-4 w-4 text-limepulse-300" />
              Explore the Platform
            </a>
          </div>
        </div>

        {/* Right Floating Optical Readout Panel */}
        <div className="lg:col-span-5 hidden lg:flex flex-col items-end gap-4">
          <div className="hero-float-chip w-full max-w-sm bg-forest-900/85 backdrop-blur-md border border-forest-600/80 p-5 rounded-sm shadow-lab">
            <div className="flex items-center justify-between mb-4">
              <span className="font-mono text-[10px] uppercase tracking-[0.2em] text-limepulse-300">
                Optical Lab Specimen
              </span>
              <span className="font-mono text-[10px] text-sage-200">LOCAL MODEL ACTIVE</span>
            </div>
            <div className="flex items-center gap-4">
              <div className="relative h-20 w-20 shrink-0">
                <svg viewBox="0 0 80 80" className="h-full w-full -rotate-90">
                  <circle cx="40" cy="40" r="33" fill="none" stroke="#224334" strokeWidth="6" />
                  <motion.circle
                    cx="40"
                    cy="40"
                    r="33"
                    fill="none"
                    stroke="#B7DF5E"
                    strokeWidth="6"
                    strokeLinecap="round"
                    strokeDasharray="207.3"
                    initial={{ strokeDashoffset: 207.3 }}
                    animate={{ strokeDashoffset: 207.3 * 0.11 }}
                    transition={{ duration: 1.6, delay: 0.4, ease: 'easeOut' }}
                  />
                </svg>
                <div className="absolute inset-0 flex flex-col items-center justify-center">
                  <span className="font-mono text-sm font-bold text-ivory-50">89</span>
                  <span className="font-mono text-[8px] uppercase text-sage-200">Score</span>
                </div>
              </div>
              <div className="space-y-1.5 flex-1">
                <p className="font-display text-lg text-ivory-50">Coiled Copper &bull; PCB</p>
                <p className="text-xs text-sage-200">
                  Transparent formula &amp; local regression engine ready for offline valuation.
                </p>
                <div className="grid grid-cols-5 gap-1 pt-1">
                  {[materialPlasticImg, materialMetalsImg, materialPaperImg, materialGlassImg, materialEwasteImg].map(
                    (src, i) => (
                      <img
                        key={i}
                        src={src}
                        alt=""
                        className="h-7 w-full object-cover rounded-[2px] border border-forest-600"
                      />
                    )
                  )}
                </div>
              </div>
            </div>
          </div>

          <div className="hero-float-chip flex items-center gap-4 bg-charcoal-950/85 backdrop-blur-md border border-forest-700/70 px-4 py-3 rounded-sm text-xs">
            <span className="flex items-center gap-1.5 text-sage-200">
              <ShieldCheck className="h-3.5 w-3.5 text-limepulse-400" /> Offline Ready
            </span>
            <span className="text-forest-600">|</span>
            <span className="flex items-center gap-1.5 text-sage-200">
              <Cpu className="h-3.5 w-3.5 text-copper-400" /> Local CNN + ML
            </span>
            <span className="text-forest-600">|</span>
            <span className="flex items-center gap-1.5 text-sage-200">
              <Database className="h-3.5 w-3.5 text-limepulse-300" /> Audit Logged
            </span>
          </div>
        </div>
      </div>

      {/* Bottom Live Telemetry Bar */}
      <div className="relative z-10 border-t border-forest-700/65 bg-forest-950/80 backdrop-blur-sm">
        <div className="max-w-7xl mx-auto px-6 sm:px-10 py-5 grid grid-cols-2 md:grid-cols-4 gap-6">
          <div>
            <p className="font-mono text-[10px] uppercase tracking-[0.18em] text-sage-400">
              Material Categories
            </p>
            <p className="font-display text-2xl text-ivory-50 mt-1">
              {stats?.material_categories ?? 6}{' '}
              <span className="text-xs font-mono text-sage-400">/ 31 subtypes</span>
            </p>
          </div>
          <div>
            <p className="font-mono text-[10px] uppercase tracking-[0.18em] text-sage-400">
              Assessments Logged
            </p>
            <p className="font-display text-2xl text-ivory-50 mt-1">
              {stats?.total_assessments?.toLocaleString() ?? '—'}
            </p>
          </div>
          <div>
            <p className="font-mono text-[10px] uppercase tracking-[0.18em] text-sage-400">
              Recovery Value Tracked
            </p>
            <p className="font-display text-2xl text-limepulse-300 mt-1">
              ${stats ? Math.round(stats.total_estimated_value).toLocaleString() : '—'}
            </p>
          </div>
          <div>
            <p className="font-mono text-[10px] uppercase tracking-[0.18em] text-sage-400">
              External Cloud APIs
            </p>
            <p className="font-display text-2xl text-copper-400 mt-1">
              0 <span className="text-xs font-mono text-sage-400">100% local</span>
            </p>
          </div>
        </div>
      </div>
    </section>
  );
};
