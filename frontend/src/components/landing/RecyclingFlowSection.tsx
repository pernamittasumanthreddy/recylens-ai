import React from 'react';
import { motion } from 'framer-motion';
import {
  Camera,
  Cpu,
  FileBarChart2,
  Gauge,
  ScanLine,
  TrendingUp,
} from 'lucide-react';
import { fadeInUp, staggerContainer } from '../../animations/variants';

const STEPS = [
  {
    num: '01',
    title: 'Image Capture',
    desc: 'Validated JPG, PNG, or WEBP stored securely with SHA-256 checksum deduplication.',
    icon: Camera,
  },
  {
    num: '02',
    title: 'OpenCV Prep',
    desc: 'Square crop, resize, bilateral denoise option, and CLAHE lighting normalization.',
    icon: ScanLine,
  },
  {
    num: '03',
    title: 'CNN Classification',
    desc: 'Local NumPy CNN + texture/FFT/edge descriptor ensemble with confidence warnings.',
    icon: Cpu,
  },
  {
    num: '04',
    title: 'Quality Grading',
    desc: '0–100 score clearly separating visual estimates from physically measured inputs.',
    icon: Gauge,
  },
  {
    num: '05',
    title: 'Value Regression',
    desc: '5 compared ML regressors paired with transparent recoverable weight formulas.',
    icon: TrendingUp,
  },
  {
    num: '06',
    title: 'Recovery Report',
    desc: 'Actionable recycling recommendations and downloadable PDF, CSV & Excel reports.',
    icon: FileBarChart2,
  },
];

export const RecyclingFlowSection: React.FC = () => (
  <section id="workflow" className="bg-ivory-100 lab-grid-bg py-24 border-b border-paper-200">
    <div className="max-w-7xl mx-auto px-6 sm:px-10">
      <motion.div
        initial="hidden"
        whileInView="visible"
        viewport={{ once: true, amount: 0.25 }}
        variants={fadeInUp}
        className="flex flex-col lg:flex-row lg:items-end justify-between gap-6 mb-14"
      >
        <div>
          <p className="font-mono text-[11px] uppercase tracking-[0.22em] text-copper-500 mb-3">
            Deterministic &amp; Auditable Architecture
          </p>
          <h2 className="font-display text-3xl sm:text-5xl font-semibold text-forest-900 tracking-tight">
            Six-Stage Valuation Pipeline
          </h2>
        </div>
        <p className="text-sm text-sage-600 max-w-md leading-relaxed">
          Every stage records real processing durations in PostgreSQL/SQLite. No simulated progress
          bars, no black-box market quotes, and no third-party inference endpoints.
        </p>
      </motion.div>

      <motion.div
        initial="hidden"
        whileInView="visible"
        viewport={{ once: true, amount: 0.15 }}
        variants={staggerContainer}
        className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-px bg-paper-300 border border-paper-300"
      >
        {STEPS.map((step) => {
          const Icon = step.icon;
          return (
            <motion.div
              key={step.num}
              variants={fadeInUp}
              className="group bg-ivory-50 hover:bg-forest-900 transition-colors duration-300 p-7 flex flex-col justify-between min-h-[210px]"
            >
              <div className="flex items-start justify-between">
                <span className="font-mono text-xs text-copper-500 group-hover:text-limepulse-300 transition-colors">
                  STEP {step.num}
                </span>
                <div className="h-9 w-9 rounded-sm bg-sage-100 group-hover:bg-forest-800 border border-sage-200 group-hover:border-forest-600 flex items-center justify-center text-forest-800 group-hover:text-limepulse-300 transition-colors">
                  <Icon className="h-4 w-4" />
                </div>
              </div>
              <div className="mt-8">
                <h3 className="font-display text-xl font-semibold text-forest-900 group-hover:text-ivory-50 transition-colors">
                  {step.title}
                </h3>
                <p className="text-sm text-sage-600 group-hover:text-sage-200 mt-2 leading-relaxed transition-colors">
                  {step.desc}
                </p>
              </div>
            </motion.div>
          );
        })}
      </motion.div>
    </div>
  </section>
);
