
import {
  useState,
  type FormEvent,
  type ChangeEvent,
} from 'react'
import { Link, useNavigate } from 'react-router'
import { isAxiosError } from 'axios'
import { register } from '../../services/authService'
import type { ClientRegistration } from '../../types/auth'

const RegisterPage = () => {
  const navigate = useNavigate()

  const [formData, setFormData] = useState<ClientRegistration>({
    first_name: '',
    last_name: '',
    phone: '',
    email: '',
    password: '',
    address: '',
  })

  const [error, setError] = useState('')
  const [isSubmitting, setIsSubmitting] = useState(false)

  const handleChange = (
    event: ChangeEvent<HTMLInputElement | HTMLTextAreaElement>,
  ) => {
    const { name, value } = event.target

    setFormData((previous) => ({
      ...previous,
      [name]: value,
    }))
  }

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    setError('')

    const cleanedData = {
      ...formData,
      first_name: formData.first_name.trim(),
      last_name: formData.last_name.trim(),
      phone: formData.phone.trim(),
      email: formData.email.trim(),
      password: formData.password,
      address: formData.address?.trim() || null,
    }

    if (
      cleanedData.first_name.length < 2 ||
      cleanedData.last_name.length < 2
    ) {
      setError('Le prénom et le nom doivent contenir au moins 2 caractères.')
      return
    }

    if (cleanedData.password.length < 8) {
      setError('Le mot de passe doit contenir au moins 8 caractères.')
      return
    }

    setIsSubmitting(true)

    try {
      await register(cleanedData)

      navigate('/login', {
        replace: true,
        state: { registered: true },
      })
    } catch (err) {
      if (isAxiosError(err)) {
        const detail = err.response?.data?.detail

        setError(
          typeof detail === 'string'
            ? detail
            : 'Impossible de créer le compte. Vérifiez les informations saisies.',
        )
      } else {
        setError('Une erreur inattendue est survenue.')
      }
    } finally {
      setIsSubmitting(false)
    }
  }

  return (
    <main className="flex min-h-screen items-center justify-center bg-slate-100 px-4 py-10">
      <div className="w-full max-w-lg rounded-2xl bg-white p-8 shadow-lg">
        <div className="mb-8 text-center">
          <h1 className="text-3xl font-bold text-blue-700">
            SmartLogi
          </h1>

          <h2 className="mt-3 text-2xl font-semibold text-slate-800">
            Créer un compte
          </h2>

          <p className="mt-2 text-sm text-slate-500">
            Inscrivez-vous pour gérer vos expéditions.
          </p>
        </div>

        <form onSubmit={handleSubmit} className="space-y-4">
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
            <div>
              <label
                htmlFor="first_name"
                className="mb-1 block text-sm font-medium text-slate-700"
              >
                Prénom
              </label>

              <input
                id="first_name"
                name="first_name"
                type="text"
                value={formData.first_name}
                onChange={handleChange}
                minLength={2}
                required
                autoComplete="given-name"
                className="w-full rounded-lg border border-slate-300 px-3 py-2 outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
              />
            </div>

            <div>
              <label
                htmlFor="last_name"
                className="mb-1 block text-sm font-medium text-slate-700"
              >
                Nom
              </label>

              <input
                id="last_name"
                name="last_name"
                type="text"
                value={formData.last_name}
                onChange={handleChange}
                minLength={2}
                required
                autoComplete="family-name"
                className="w-full rounded-lg border border-slate-300 px-3 py-2 outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
              />
            </div>
          </div>

          <div>
            <label
              htmlFor="phone"
              className="mb-1 block text-sm font-medium text-slate-700"
            >
              Téléphone
            </label>

            <input
              id="phone"
              name="phone"
              type="tel"
              value={formData.phone}
              onChange={handleChange}
              required
              autoComplete="tel"
              className="w-full rounded-lg border border-slate-300 px-3 py-2 outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
            />
          </div>

          <div>
            <label
              htmlFor="email"
              className="mb-1 block text-sm font-medium text-slate-700"
            >
              Adresse e-mail
            </label>

            <input
              id="email"
              name="email"
              type="email"
              value={formData.email}
              onChange={handleChange}
              required
              autoComplete="email"
              className="w-full rounded-lg border border-slate-300 px-3 py-2 outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
            />
          </div>

          <div>
            <label
              htmlFor="password"
              className="mb-1 block text-sm font-medium text-slate-700"
            >
              Mot de passe
            </label>

            <input
              id="password"
              name="password"
              type="password"
              value={formData.password}
              onChange={handleChange}
              minLength={8}
              required
              autoComplete="new-password"
              className="w-full rounded-lg border border-slate-300 px-3 py-2 outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
            />

            <p className="mt-1 text-xs text-slate-500">
              8 caractères minimum.
            </p>
          </div>

          <div>
            <label
              htmlFor="address"
              className="mb-1 block text-sm font-medium text-slate-700"
            >
              Adresse <span className="text-slate-400">(facultatif)</span>
            </label>

            <textarea
              id="address"
              name="address"
              value={formData.address ?? ''}
              onChange={handleChange}
              rows={2}
              autoComplete="street-address"
              className="w-full resize-none rounded-lg border border-slate-300 px-3 py-2 outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
            />
          </div>

          {error && (
            <p
              role="alert"
              className="rounded-lg bg-red-50 p-3 text-sm text-red-700"
            >
              {error}
            </p>
          )}

          <button
            type="submit"
            disabled={isSubmitting}
            className="w-full rounded-lg bg-blue-600 px-4 py-3 font-semibold text-white transition hover:bg-blue-700 disabled:cursor-not-allowed disabled:opacity-60"
          >
            {isSubmitting ? 'Création du compte...' : 'Créer mon compte'}
          </button>
        </form>

        <p className="mt-6 text-center text-sm text-slate-600">
          Vous avez déjà un compte ?{' '}
          <Link
            to="/login"
            className="font-semibold text-blue-600 hover:underline"
          >
            Se connecter
          </Link>
        </p>
      </div>
    </main>
  )
}

export default RegisterPage
