import React, { useState } from 'react';
import { motion } from 'framer-motion';
import { ArrowUpRight } from 'lucide-react';
import { Link } from 'react-router-dom';
import materialPlasticImg from '../../assets/images/material-plastic.jpg';
import materialMetalsImg from '../../assets/images/material-metals.jpg';
import materialPaperImg from '../../assets/images/material-paper.jpg';
import materialGlassImg from '../../assets/images/material-glass.jpg';
import materialEwasteImg from '../../assets/images/material-ewaste.jpg';
import { fadeInUp } from '../../animations/variants';

const ATLAS_ITEMS = [
  {
    code: 'metals',
    name: 'Metals & Alloys',
    subtypes: 'Aluminium · Copper · Iron · Steel · Brass · Other',
    rateRange: '$0.24 – $7.65 / kg*',
    image: materialMetalsImg,
    note: 'High secondary smelting recovery with substantial embodied energy savings.',
  },
  {
    code: 'electronic_waste',
    name: 'Electronic Waste',
    subtypes: 'Circuit Boards · Components · Cables · Computer Parts',
    rateRange: '$2.90 – $11.50 / kg*',
    image: materialEwasteImg,
    note: 'Prioritizes refurbishment or specialized refining for copper & precious metals.',
  },
  {
    code: 'plastic',
    name: 'Polymers & Plastics',
    subtypes: 'PET · HDPE · PVC · LDPE · PP · PS · Mixed',
    rateRange: '$0.14 – $0.56 / kg*',
    image: materialPlasticImg,
    note: 'Visual screening flags resin cues; physical verification recommended before baling.',
  },
  {
    code: 'paper',
    name: 'Paper & Fiber',
    subtypes: 'Cardboard · Office Paper · Newspaper · Packaging',
    rateRange: '$0.09 – $0.22 / kg*',
    image: materialPaperImg,
    note: 'Moisture-sensitive grading penalizes wet or grease-contaminated fiber bales.',
  },
  {
    code: 'glass',
    name: 'Glass Cullet',
    subtypes: 'Clear · Green · Brown · Mixed Glass',
    rateRange: '$0.04 – $0.08 / kg*',
    image: materialGlassImg,
    note: 'Color-sorted cullet enables direct furnace remelting with lower batch rejects.',
  },
];

export const MaterialAtlasSection: React.FC = () => {
  const [selected, setSelected] = useState(0);
  const current = ATLAS_ITEMS[selected];

  return (
    <section id="atlas" className="bg-forest-950 text-ivory-50 py-24 relative overflow-hidden">
      <div className="max-w-7xl mx-auto px-6 sm:px-10">
        <motion.div
          initial="hidden"
          whileInView="visible"
          viewport={{ once: true, amount: 0.25 }}
          variants={fadeInUp}
          className="flex flex-col lg:flex-row lg:items-end justify-between gap-6 mb-12"
        >
          <div>
            <p className="font-mono text-[11px] uppercase tracking-[0.22em] text-limepulse-300 mb-3">
              Supported Material Taxonomy
            </p>
            <h2 className="font-display text-3xl sm:text-5xl font-semibold tracking-tight">
              The Material Intelligence Atlas
            </h2>
          </div>
          <p className="text-xs font-mono text-sage-400 max-w-sm">
            *Baseline local reference rates stored in database — editable by Super Administrators.
            Not live external market quotes.
          </p>
        </motion.div>

        <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-stretch">
          {/* Interactive selector rail */}
          <div className="lg:col-span-5 flex flex-col divide-y divide-forest-700/80 border-y border-forest-700/80">
            {ATLAS_ITEMS.map((item, idx) => {
              const active = idx === selected;
              return (
                <button
                  key={item.code}
                  type="button"
                  onClick={() => setSelected(idx)}
                  className={`text-left py-5 px-4 transition-all flex items-center justify-between gap-4 ${
                    active
                      ? 'bg-forest-800/90 border-l-4 border-l-limepulse-400'
                      : 'hover:bg-forest-900/70 border-l-4 border-l-transparent'
                  }`}
                >
                  <div>
                    <p
                      className={`font-display text-xl font-medium ${
                        active ? 'text-ivory-50' : 'text-sage-200'
                      }`}
                    >
                      {item.name}
                    </p>
                    <p className="font-mono text-[10px] tracking-wider text-sage-400 mt-1">
                      {item.subtypes}
                    </p>
                  </div>
                  <ArrowUpRight
                    className={`h-5 w-5 shrink-0 transition-transform ${
                      active ? 'text-limepulse-300 translate-x-0.5 -translate-y-0.5' : 'text-forest-600'
                    }`}
                  />
                </button>
              );
            })}
          </div>

          {/* High-res studio showcase panel */}
          <div className="lg:col-span-7 relative rounded-sm overflow-hidden border border-forest-700 min-h-[420px] flex flex-col justify-end">
            <motion.img
              key={current.code}
              src={current.image}
              alt={current.name}
              initial={{ opacity: 0.25, scale: 1.04 }}
              animate={{ opacity: 1, scale: 1 }}
              transition={{ duration: 0.55 }}
              className="absolute inset-0 h-full w-full object-cover"
            />
            <div className="absolute inset-0 bg-gradient-to-t from-forest-950 via-forest-950/45 to-transparent" />
            <div className="relative z-10 p-7 sm:p-9">
              <div className="inline-flex items-center gap-2 font-mono text-[10px] uppercase tracking-[0.2em] bg-forest-950/80 border border-limepulse-400/40 text-limepulse-300 px-3 py-1 rounded-sm mb-3">
                Baseline: {current.rateRange}
              </div>
              <h3 className="font-display text-3xl text-ivory-50">{current.name}</h3>
              <p className="text-sm text-sage-100 mt-2 max-w-lg leading-relaxed">{current.note}</p>
              <Link
                to="/analyze"
                className="inline-flex items-center gap-1.5 text-xs font-mono uppercase tracking-widest text-copper-400 hover:text-limepulse-300 mt-5 transition-colors"
              >
                Analyze {current.name} Specimen <ArrowUpRight className="h-3.5 w-3.5" />
              </Link>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
};
