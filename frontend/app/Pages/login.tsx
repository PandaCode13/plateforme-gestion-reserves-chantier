'use client';

import { useEffect, useState, type FormEvent } from 'react';
import { useRouter } from 'next/navigation';
import '../Style/LoginPage.css';

type AuthUser = {
    id: string;
    email: string;
    name: string;
    role: string;
};

type AuthResponse = {
    user: AuthUser;
};

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? 'http://localhost:8000';

function getRolePath(role: string): string | null {
    switch (role) {
        case 'Administrateur':
            return '/administrateur';
        case 'Conducteur de travaux':
            return '/conducteur';
        case 'Maître d’œuvre / OPC':
            return '/maitre-oeuvre-opc';
        case 'Entreprise intervenante':
            return '/entreprise';
        default:
            return null;
    }
}

const demoAccounts = [
    { email: 'admin@teknosure.test', password: 'DemoAdmin2026!', role: 'Administrateur' },
    { email: 'conducteur@teknosure.test', password: 'DemoChantier2026!', role: 'Conducteur de travaux' },
    { email: 'moe@teknosure.test', password: 'DemoMoe2026!', role: 'Maître d’œuvre / OPC' },
    { email: 'entreprise@teknosure.test', password: 'DemoEntreprise2026!', role: 'Entreprise intervenante' },
];

function isAuthResponse(value: unknown): value is AuthResponse {
    if (typeof value !== 'object' || value === null || !('user' in value)) {
        return false;
    }

    const user = value.user;
    return (
        typeof user === 'object' &&
        user !== null &&
        'id' in user &&
        'email' in user &&
        'name' in user &&
        'role' in user &&
        typeof user.id === 'string' &&
        typeof user.email === 'string' &&
        typeof user.name === 'string' &&
        typeof user.role === 'string'
    );
}

async function getResponseError(response: Response): Promise<string> {
    try {
        const body: unknown = await response.json();
        if (
            typeof body === 'object' &&
            body !== null &&
            'detail' in body &&
            typeof body.detail === 'string'
        ) {
            return body.detail;
        }
    } catch {
        return `Le serveur a répondu avec le code ${response.status}.`;
    }

    return `Le serveur a répondu avec le code ${response.status}.`;
}

function getErrorMessage(error: unknown): string {
    return error instanceof Error
        ? error.message
        : 'Une erreur inattendue est survenue. Réessayez.';
}

function LoginPage() {
    const router = useRouter();
    const [user, setUser] = useState<AuthUser | null>(null);
    const [isCheckingSession, setIsCheckingSession] = useState(true);
    const [isSubmitting, setIsSubmitting] = useState(false);
    const [errorMessage, setErrorMessage] = useState<string | null>(null);
    const [statusMessage, setStatusMessage] = useState<string | null>(null);

    useEffect(() => {
        const controller = new AbortController();

        async function restoreSession() {
            try {
                const response = await fetch(`${API_URL}/api/auth/me`, {
                    credentials: 'include',
                    signal: controller.signal,
                });

                if (response.status === 401) {
                    return;
                }

                if (!response.ok) {
                    throw new Error(await getResponseError(response));
                }

                const result: unknown = await response.json();
                if (!isAuthResponse(result)) {
                    throw new Error('Réponse de session invalide.');
                }

                setUser(result.user);
                const rolePath = getRolePath(result.user.role);
                if (rolePath) {
                    router.replace(rolePath);
                }
            } catch (error: unknown) {
                if (error instanceof Error && error.name === 'AbortError') {
                    return;
                }
                setErrorMessage(getErrorMessage(error));
            } finally {
                if (!controller.signal.aborted) {
                    setIsCheckingSession(false);
                }
            }
        }

        void restoreSession();
        return () => controller.abort();
    }, []);

    async function handleSubmit(event: FormEvent<HTMLFormElement>) {
        event.preventDefault();
        setErrorMessage(null);
        setStatusMessage(null);
        setIsSubmitting(true);

        const formData = new FormData(event.currentTarget);
        const email = String(formData.get('email') ?? '');
        const password = String(formData.get('password') ?? '');

        try {
            const response = await fetch(`${API_URL}/api/auth/login`, {
                method: 'POST',
                credentials: 'include',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ email, password }),
            });

            if (!response.ok) {
                throw new Error(await getResponseError(response));
            }

            const result: unknown = await response.json();
            if (!isAuthResponse(result)) {
                throw new Error('Réponse de connexion invalide.');
            }

            setUser(result.user);
            setStatusMessage('Connexion réussie.');
            const rolePath = getRolePath(result.user.role);
            if (rolePath) {
                router.push(rolePath);
            }
        } catch (error: unknown) {
            setErrorMessage(getErrorMessage(error));
        } finally {
            setIsSubmitting(false);
        }
    }

    async function handleLogout() {
        setErrorMessage(null);
        setStatusMessage(null);
        setIsSubmitting(true);

        try {
            const response = await fetch(`${API_URL}/api/auth/logout`, {
                method: 'POST',
                credentials: 'include',
            });

            if (!response.ok) {
                throw new Error(await getResponseError(response));
            }

            setUser(null);
            setStatusMessage('Vous êtes déconnecté.');
        } catch (error: unknown) {
            setErrorMessage(getErrorMessage(error));
        } finally {
            setIsSubmitting(false);
        }
    }

    return (
        <main className="login-page">
            <section className="login-card" aria-labelledby="login-title" aria-busy={isCheckingSession}>
                <header className="login-card__header">
                    <p className="login-card__brand">BTP Web App</p>
                    <h1 id="login-title">{user ? 'Espace connecté' : 'Connexion'}</h1>
                    <p className="login-card__intro">
                        {user ? 'Votre session chantier est active.' : 'Accédez à votre espace chantier'}
                    </p>
                </header>

                {user ? (
                    <div className="login-session">
                        <p className="login-session__greeting">Bienvenue, {user.name}</p>
                        <dl className="login-session__details">
                            <div>
                                <dt>Compte</dt>
                                <dd>{user.email}</dd>
                            </div>
                            <div>
                                <dt>Rôle</dt>
                                <dd>{user.role}</dd>
                            </div>
                        </dl>
                        <button type="button" onClick={handleLogout} disabled={isSubmitting}>
                            {isSubmitting ? 'Déconnexion…' : 'Se déconnecter'}
                        </button>
                    </div>
                ) : (
                    <form onSubmit={handleSubmit}>
                        <div className="login-field">
                            <label htmlFor="email">Adresse e-mail</label>
                            <input
                                id="email"
                                type="email"
                                name="email"
                                placeholder="nom@entreprise.fr"
                                autoComplete="username"
                                required
                            />
                        </div>
                        <div className="login-field">
                            <label htmlFor="password">Mot de passe</label>
                            <input
                                id="password"
                                type="password"
                                name="password"
                                placeholder="Votre mot de passe"
                                autoComplete="current-password"
                                required
                            />
                        </div>
                        {errorMessage && (
                            <p className="login-feedback login-feedback--error" role="alert">
                                {errorMessage}
                            </p>
                        )}
                        {statusMessage && (
                            <p className="login-feedback login-feedback--success" role="status">
                                {statusMessage}
                            </p>
                        )}
                        <button type="submit" disabled={isCheckingSession || isSubmitting}>
                            {isCheckingSession
                                ? 'Vérification…'
                                : isSubmitting
                                  ? 'Connexion…'
                                  : 'Se connecter'}
                        </button>
                    </form>
                )}

                {errorMessage && user && (
                    <p className="login-feedback login-feedback--error" role="alert">
                        {errorMessage}
                    </p>
                )}
                {statusMessage && user && (
                    <p className="login-feedback login-feedback--success" role="status">
                        {statusMessage}
                    </p>
                )}

                {!user && process.env.NODE_ENV === 'development' && (
                    <aside className="login-demo" aria-labelledby="demo-title">
                        <h2 id="demo-title">Comptes de démonstration</h2>
                        <ul>
                            {demoAccounts.map((account) => (
                                <li key={account.email}>
                                    <strong>{account.role}</strong>
                                    <span>{account.email}</span>
                                    <code>{account.password}</code>
                                </li>
                            ))}
                        </ul>
                        <p>Disponibles uniquement si ENABLE_DEMO_USERS=true côté backend.</p>
                    </aside>
                )}
            </section>
        </main>
    );
}

export default LoginPage;
