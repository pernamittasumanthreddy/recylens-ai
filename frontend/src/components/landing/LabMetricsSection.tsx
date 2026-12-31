import React from 'react';
import { Link } from 'react-router-dom';
import { motion } from 'framer-motion';
import { ArrowRight, CheckCircle2, Lock, Server, SlidersHorizontal } from 'lucide-react';
import { BrandLogo } from '../common/BrandLogo';
import { fadeInUp } from '../../animations/variants';

export const LabMetricsSection: React.FC = () => (
  <section id="laboratory" className="bg-ivory-200 py-24 border-b border-paper-300">
    <div className="max-w-7xl mx-auto px-6 sm:px-10 grid grid-cols-1 lg:grid-cols-12 gap-12 items-center">
      <motion.div
        initial="hidden"
        whileInView="visible"
        viewport={{ once: true, amount: 0.3 }}
        variants={fadeInUp}
        className="lg:col-span-6"
      >
        <p className="font-mono text-[11px] uppercase tracking-[0.22em] text-copper-500 mb-3">
          Scientific Integrity Standard
        </p>
        <h2 className="font-display text-3xl sm:text-5xl font-semibold text-forest-900 leading-tight">
          Transparent Valuation. Never Black-Box Claims.
        </h2>
        <p className="text-sm sm:text-base text-charcoal-700 mt-5 leading-relaxed">
          RecycLens AI refuses to obscure how recycling valuations are derived. Every estimate
          displays its base local rate, quality multiplier, contamination deduction, processing
          cost, and trained model version side by side.
        </p>

        <ul className="mt-7 space-y-3">
          {[
            'Strict Zero External API policy — runs entirely offline after install.',
            'Separates visual camera screening from physically measured purity readings.',
            'Explicitly labels development-sample models until production images are trained.',
            'Role-based controls for Admins, Managers, Inspectors, Dealers & Customers.',
          ].map((line) => (
            <li key={line} className="flex items-start gap-3 text-sm text-forest-900">
              <CheckCircle2 className="h-4 w-4 text-forest-700 shrink-0 mt-0.5" />
              <span>{line}</span>
            </li>
          ))}
        </ul>

        <div className="mt-8">
          <Link
            to="/register"
            className="inline-flex items-center gap-2 bg-forest-800 hover:bg-forest-700 text-ivory-50 px-6 py-3.5 rounded-sm text-sm font-medium transition-colors"
          >
            Create Laboratory Account <ArrowRight className="h-4 w-4" />
          </Link>
        </div>
      </motion.div>

      {/* Formula Showcase Ledger */}
      <motion.div
        initial="hidden"
        whileInView="visible"
        viewport={{ once: true, amount: 0.3 }}
        variants={fadeInUp}
        className="lg:col-span-6 bg-ivory-50 border border-paper-300 shadow-lab p-7 sm:p-9 rounded-sm"
      >
        <div className="flex items-center justify-between pb-4 border-b border-paper-200">
          <span className="font-mono text-[10px] uppercase tracking-[0.2em] text-forest-700">
            Valuation Ledger Equation
          </span>
          <span className="font-mono text-[10px] text-copper-500">LOCAL REGRESSION</span>
        </div>

        <div className="py-6 space-y-5 font-mono text-sm">
          <div className="p-4 bg-sage-100/70 border border-sage-200 rounded-sm">
            <p className="text-[10px] uppercase tracking-widest text-sage-600 mb-1">
              Gross Material Value
            </p>
            <p className="text-forest-900 font-semibold">
              Recoverable Weight (kg) &times; Quality-Adjusted Rate ($/kg)
            </p>
          </div>
          <div className="p-4 bg-ivory-200 border border-paper-300 rounded-sm">
            <p className="text-[10px] uppercase tracking-widest text-sage-600 mb-1">
              Net Recovery Value
            </p>
            <p className="text-forest-900 font-semibold">
              Gross Material Value &minus; Processing Cost
            </p>
          </div>
        </div>

        <div className="grid grid-cols-3 gap-4 pt-4 border-t border-paper-200">
          <div>
            <Lock className="h-4 w-4 text-forest-700 mb-1.5" />
            <p className="font-mono text-[10px] uppercase text-sage-600">RBAC Auth</p>
            <p className="text-xs font-medium text-forest-900 mt-0.5">5 Roles + Audit</p>
          </div>
          <div>
            <Server className="h-4 w-4 text-copper-500 mb-1.5" />
            <p className="font-mono text-[10px] uppercase text-sage-600">Data Storage</p>
            <p className="text-xs font-medium text-forest-900 mt-0.5">PostgreSQL Ready</p>
          </div>
          <div>
            <SlidersHorizontal className="h-4 w-4 text-forest-700 mb-1.5" />
            <p className="font-mono text-[10px] uppercase text-sage-600">ML Models</p>
            <p className="text-xs font-medium text-forest-900 mt-0.5">CNN + 5 Regressors</p>
          </div>
        </div>
      </motion.div>
    </div>
  </section>
);

export const FooterSection: React.FC = () => (
  <footer className="bg-charcoal-950 text-sage-200 py-14">
    <div className="max-w-7xl mx-auto px-6 sm:px-10 flex flex-col md:flex-row items-start md:items-center justify-between gap-8">
      <div>
        <BrandLogo variant="light" />
        <p className="text-xs text-sage-400 mt-3 max-w-sm leading-relaxed">
          Industrial sustainability intelligence platform powered exclusively by local computer
          vision, scikit-learn/XGBoost regression, and administrator-governed material rates.
        </p>
      </div>
      <div className="flex flex-wrap gap-6 font-mono text-xs uppercase tracking-wider">
        <Link to="/analyze" className="hover:text-limepulse-300 transition-colors">
          Analyze
        </Link>
        <Link to="/overview" className="hover:text-limepulse-300 transition-colors">
          Dashboard
        </Link>
        <Link to="/models" className="hover:text-limepulse-300 transition-colors">
          Model Lab
        </Link>
        <Link to="/login" className="hover:text-limepulse-300 transition-colors">
          Sign In
        </Link>
      </div>
    </div>
  </footer>
);
