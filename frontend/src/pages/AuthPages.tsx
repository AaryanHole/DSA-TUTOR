import { useState } from 'react';
import { Link } from 'react-router-dom';
import { ArrowLeft, Eye, EyeOff, AlertCircle, Sun, Moon, Monitor } from 'lucide-react';
import { useTheme, type ThemePreference } from '../theme/ThemeProvider';

function AuthShell({ title, subtitle, children }: { title: string; subtitle: string; children: React.ReactNode }) {
  const { preference, setPreference } = useTheme();

  return (
    <div
      className="min-h-[100dvh] flex flex-col px-4 py-6"
      style={{ backgroundColor: 'var(--bg)', color: 'var(--text)' }}
    >
      <header className="w-full max-w-5xl mx-auto flex items-center justify-between">
        <Link
          to="/"
          className="inline-flex items-center gap-2 text-xs font-medium transition-colors"
          style={{ color: 'var(--text-muted)' }}
        >
          <ArrowLeft className="w-3.5 h-3.5" /> Back to chat
        </Link>

        <div
          className="inline-flex items-center rounded-lg border p-0.5"
          style={{ borderColor: 'var(--border)', backgroundColor: 'var(--bg-surface)' }}
          role="group"
          aria-label="Theme"
        >
          {(
            [
              { id: 'light', icon: Sun, label: 'Light' },
              { id: 'dark', icon: Moon, label: 'Dark' },
              { id: 'system', icon: Monitor, label: 'System' },
            ] as { id: ThemePreference; icon: typeof Sun; label: string }[]
          ).map(({ id, icon: Icon, label }) => (
            <button
              key={id}
              type="button"
              onClick={() => setPreference(id)}
              title={label}
              aria-label={`${label} theme`}
              className="p-1.5 rounded-md transition-colors"
              style={{
                backgroundColor: preference === id ? 'var(--bg-elevated)' : 'transparent',
                color: preference === id ? 'var(--text)' : 'var(--text-muted)',
              }}
            >
              <Icon className="w-3.5 h-3.5" />
            </button>
          ))}
        </div>
      </header>

      <main className="flex-1 flex items-center justify-center py-8">
        <div className="w-full max-w-sm space-y-6">
          <div className="space-y-1.5 text-center">
            <div className="inline-flex items-center justify-center w-9 h-9 rounded-lg border font-mono text-xs font-semibold mb-2" style={{ borderColor: 'var(--border-strong)', backgroundColor: 'var(--bg-surface)', color: 'var(--text)' }}>
              DT
            </div>
            <h1 className="text-xl font-semibold tracking-tight">{title}</h1>
            <p className="text-sm" style={{ color: 'var(--text-muted)' }}>
              {subtitle}
            </p>
          </div>

          <div
            className="rounded-xl border p-6 space-y-4"
            style={{ backgroundColor: 'var(--bg-elevated)', borderColor: 'var(--border)' }}
          >
            {children}
          </div>

          <p className="text-center text-[11px] leading-relaxed" style={{ color: 'var(--text-muted)' }}>
            By continuing, you agree to the DSA-TUTOR{' '}
            <span className="underline underline-offset-2">Terms of Service</span> and{' '}
            <span className="underline underline-offset-2">Privacy Policy</span>.
          </p>
        </div>
      </main>
    </div>
  );
}

function Notice({ message }: { message: string }) {
  return (
    <div
      className="flex items-start gap-2 rounded-lg border px-3 py-2.5 text-xs leading-relaxed"
      style={{
        backgroundColor: 'var(--warning-soft)',
        borderColor: 'var(--warning-border)',
        color: 'var(--warning)',
      }}
      role="status"
    >
      <AlertCircle className="w-4 h-4 shrink-0 mt-0.5" />
      <span>{message}</span>
    </div>
  );
}

function GoogleButton({ onClick }: { onClick: () => void }) {
  return (
    <button
      type="button"
      onClick={onClick}
      className="w-full h-10 px-4 rounded-lg border text-sm font-medium inline-flex items-center justify-center gap-2.5 transition-colors cursor-pointer"
      style={{
        borderColor: 'var(--border-strong)',
        backgroundColor: 'var(--bg-elevated)',
        color: 'var(--text)',
      }}
    >
      <svg viewBox="0 0 24 24" className="w-4 h-4" aria-hidden="true">
        <path fill="#4285F4" d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92c-.26 1.37-1.04 2.53-2.21 3.31v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.09z" />
        <path fill="#34A853" d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z" />
        <path fill="#FBBC05" d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.07H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.93l3.66-2.84z" />
        <path fill="#EA4335" d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.07l3.66 2.84c.87-2.6 3.3-4.53 6.16-4.53z" />
      </svg>
      Continue with Google
    </button>
  );
}

const BACKEND_NOTICE =
  'Authentication backend is not yet connected in this local single-user build. No credentials are stored or transmitted. Connect an auth provider (e.g., JWT/OAuth API) before enabling sign-in.';

export function LoginPage() {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [showPwd, setShowPwd] = useState(false);
  const [useEmailOnly, setUseEmailOnly] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setNotice(null);
    if (!email.trim() || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) {
      return setError('Enter a valid email address.');
    }
    if (!useEmailOnly && password.length < 8) {
      return setError('Password must be at least 8 characters.');
    }
    setLoading(true);
    setTimeout(() => {
      setLoading(false);
      setNotice(BACKEND_NOTICE);
    }, 250);
  };

  return (
    <AuthShell title="Sign in to DSA-TUTOR" subtitle="Continue your DSA conversations across devices">
      <GoogleButton onClick={() => setNotice(BACKEND_NOTICE)} />

      <div className="flex items-center gap-3 text-[11px]" style={{ color: 'var(--text-muted)' }}>
        <span className="h-px flex-1" style={{ backgroundColor: 'var(--border)' }} />
        <span>or</span>
        <span className="h-px flex-1" style={{ backgroundColor: 'var(--border)' }} />
      </div>

      <form onSubmit={handleSubmit} className="space-y-3" noValidate>
        <div className="space-y-1">
          <label htmlFor="login-email" className="block text-xs font-medium" style={{ color: 'var(--text-secondary)' }}>
            Email address
          </label>
          <input
            id="login-email"
            type="email"
            autoComplete="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            placeholder="you@example.com"
            className="w-full h-10 px-3 rounded-lg border text-sm focus:outline-none focus:ring-2 focus:ring-blue-500/30"
            style={{ backgroundColor: 'var(--bg)', borderColor: 'var(--border-strong)', color: 'var(--text)' }}
          />
        </div>

        {!useEmailOnly && (
          <div className="space-y-1">
            <div className="flex items-center justify-between">
              <label htmlFor="login-password" className="text-xs font-medium" style={{ color: 'var(--text-secondary)' }}>
                Password
              </label>
              <Link to="/forgot-password" className="text-xs font-medium" style={{ color: 'var(--accent)' }}>
                Forgot password?
              </Link>
            </div>
            <div className="relative">
              <input
                id="login-password"
                type={showPwd ? 'text' : 'password'}
                autoComplete="current-password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="••••••••"
                className="w-full h-10 pl-3 pr-10 rounded-lg border text-sm focus:outline-none focus:ring-2 focus:ring-blue-500/30"
                style={{ backgroundColor: 'var(--bg)', borderColor: 'var(--border-strong)', color: 'var(--text)' }}
              />
              <button
                type="button"
                onClick={() => setShowPwd((v) => !v)}
                aria-label={showPwd ? 'Hide password' : 'Show password'}
                className="absolute right-2.5 top-1/2 -translate-y-1/2"
                style={{ color: 'var(--text-muted)' }}
              >
                {showPwd ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
              </button>
            </div>
          </div>
        )}

        {error && (
          <p className="text-xs font-medium" style={{ color: 'var(--danger)' }} role="alert">
            {error}
          </p>
        )}
        {notice && <Notice message={notice} />}

        <button
          type="submit"
          disabled={loading}
          className="w-full h-10 rounded-lg text-sm font-medium transition-colors disabled:opacity-60 cursor-pointer"
          style={{ backgroundColor: 'var(--accent)', color: 'var(--accent-text)' }}
        >
          {loading ? 'Checking...' : useEmailOnly ? 'Continue with email' : 'Sign in'}
        </button>

        <button
          type="button"
          onClick={() => { setUseEmailOnly((v) => !v); setError(null); setNotice(null); }}
          className="w-full text-xs py-1 transition-colors cursor-pointer"
          style={{ color: 'var(--text-muted)' }}
        >
          {useEmailOnly ? 'Sign in with password instead' : 'Continue with email link only'}
        </button>
      </form>

      <p className="text-center text-xs pt-1 border-t" style={{ borderColor: 'var(--border)', color: 'var(--text-muted)' }}>
        New to DSA-TUTOR?{' '}
        <Link to="/signup" className="font-medium" style={{ color: 'var(--accent)' }}>
          Create account
        </Link>
      </p>
    </AuthShell>
  );
}

export function SignupPage() {
  const [name, setName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [showPwd, setShowPwd] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(null);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setNotice(null);
    if (name.trim().length < 2) return setError('Enter your full name.');
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) return setError('Enter a valid email address.');
    if (password.length < 8) return setError('Password must be at least 8 characters.');
    setNotice(BACKEND_NOTICE);
  };

  return (
    <AuthShell title="Create your account" subtitle="Save your DSA study conversations and preferences">
      <GoogleButton onClick={() => setNotice(BACKEND_NOTICE)} />

      <div className="flex items-center gap-3 text-[11px]" style={{ color: 'var(--text-muted)' }}>
        <span className="h-px flex-1" style={{ backgroundColor: 'var(--border)' }} />
        <span>or</span>
        <span className="h-px flex-1" style={{ backgroundColor: 'var(--border)' }} />
      </div>

      <form onSubmit={handleSubmit} className="space-y-3" noValidate>
        <div className="space-y-1">
          <label htmlFor="signup-name" className="block text-xs font-medium" style={{ color: 'var(--text-secondary)' }}>
            Full name
          </label>
          <input
            id="signup-name"
            type="text"
            autoComplete="name"
            value={name}
            onChange={(e) => setName(e.target.value)}
            placeholder="Alex Rivera"
            className="w-full h-10 px-3 rounded-lg border text-sm focus:outline-none focus:ring-2 focus:ring-blue-500/30"
            style={{ backgroundColor: 'var(--bg)', borderColor: 'var(--border-strong)', color: 'var(--text)' }}
          />
        </div>

        <div className="space-y-1">
          <label htmlFor="signup-email" className="block text-xs font-medium" style={{ color: 'var(--text-secondary)' }}>
            Email address
          </label>
          <input
            id="signup-email"
            type="email"
            autoComplete="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            placeholder="you@example.com"
            className="w-full h-10 px-3 rounded-lg border text-sm focus:outline-none focus:ring-2 focus:ring-blue-500/30"
            style={{ backgroundColor: 'var(--bg)', borderColor: 'var(--border-strong)', color: 'var(--text)' }}
          />
        </div>

        <div className="space-y-1">
          <label htmlFor="signup-password" className="block text-xs font-medium" style={{ color: 'var(--text-secondary)' }}>
            Password
          </label>
          <div className="relative">
            <input
              id="signup-password"
              type={showPwd ? 'text' : 'password'}
              autoComplete="new-password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="At least 8 characters"
              className="w-full h-10 pl-3 pr-10 rounded-lg border text-sm focus:outline-none focus:ring-2 focus:ring-blue-500/30"
              style={{ backgroundColor: 'var(--bg)', borderColor: 'var(--border-strong)', color: 'var(--text)' }}
            />
            <button
              type="button"
              onClick={() => setShowPwd((v) => !v)}
              aria-label={showPwd ? 'Hide password' : 'Show password'}
              className="absolute right-2.5 top-1/2 -translate-y-1/2"
              style={{ color: 'var(--text-muted)' }}
            >
              {showPwd ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
            </button>
          </div>
        </div>

        {error && (
          <p className="text-xs font-medium" style={{ color: 'var(--danger)' }} role="alert">
            {error}
          </p>
        )}
        {notice && <Notice message={notice} />}

        <button
          type="submit"
          className="w-full h-10 rounded-lg text-sm font-medium transition-colors cursor-pointer"
          style={{ backgroundColor: 'var(--accent)', color: 'var(--accent-text)' }}
        >
          Create account
        </button>
      </form>

      <p className="text-center text-xs pt-1 border-t" style={{ borderColor: 'var(--border)', color: 'var(--text-muted)' }}>
        Already have an account?{' '}
        <Link to="/login" className="font-medium" style={{ color: 'var(--accent)' }}>
          Sign in
        </Link>
      </p>
    </AuthShell>
  );
}

export function ForgotPasswordPage() {
  const [email, setEmail] = useState('');
  const [error, setError] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(null);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setNotice(null);
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) return setError('Enter a valid email address.');
    setNotice(BACKEND_NOTICE);
  };

  return (
    <AuthShell title="Reset your password" subtitle="Enter your email to request a password reset link">
      <form onSubmit={handleSubmit} className="space-y-3" noValidate>
        <div className="space-y-1">
          <label htmlFor="reset-email" className="block text-xs font-medium" style={{ color: 'var(--text-secondary)' }}>
            Email address
          </label>
          <input
            id="reset-email"
            type="email"
            autoComplete="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            placeholder="you@example.com"
            className="w-full h-10 px-3 rounded-lg border text-sm focus:outline-none focus:ring-2 focus:ring-blue-500/30"
            style={{ backgroundColor: 'var(--bg)', borderColor: 'var(--border-strong)', color: 'var(--text)' }}
          />
        </div>

        {error && (
          <p className="text-xs font-medium" style={{ color: 'var(--danger)' }} role="alert">
            {error}
          </p>
        )}
        {notice && <Notice message={notice} />}

        <button
          type="submit"
          className="w-full h-10 rounded-lg text-sm font-medium transition-colors cursor-pointer"
          style={{ backgroundColor: 'var(--accent)', color: 'var(--accent-text)' }}
        >
          Send reset link
        </button>
      </form>

      <p className="text-center text-xs pt-1 border-t" style={{ borderColor: 'var(--border)', color: 'var(--text-muted)' }}>
        Remembered your password?{' '}
        <Link to="/login" className="font-medium" style={{ color: 'var(--accent)' }}>
          Back to sign in
        </Link>
      </p>
    </AuthShell>
  );
}
