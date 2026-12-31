import React from 'react';
import { AlertTriangle, RotateCcw } from 'lucide-react';
import { Button } from '../ui';

interface State {
  hasError: boolean;
  message: string;
}

export class ErrorBoundary extends React.Component<{ children: React.ReactNode }, State> {
  state: State = { hasError: false, message: '' };

  static getDerivedStateFromError(error: Error): State {
    return { hasError: true, message: error.message || 'Unexpected interface error.' };
  }

  render() {
    if (this.state.hasError) {
      return (
        <div className="min-h-[60vh] flex flex-col items-center justify-center p-8 text-center">
          <div className="h-12 w-12 rounded-sm bg-copper-500/15 border border-copper-500/35 flex items-center justify-center text-copper-600 mb-4">
            <AlertTriangle className="h-6 w-6" />
          </div>
          <h2 className="font-display text-2xl font-semibold text-forest-900">
            Something interrupted this view
          </h2>
          <p className="text-sm text-sage-600 mt-2 max-w-md">{this.state.message}</p>
          <Button
            className="mt-5"
            variant="outline"
            icon={<RotateCcw className="h-4 w-4" />}
            onClick={() => this.setState({ hasError: false, message: '' })}
          >
            Try Again
          </Button>
        </div>
      );
    }
    return this.props.children;
  }
}
