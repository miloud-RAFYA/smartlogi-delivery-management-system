
import { useEffect, useState, type FormEvent } from 'react'
import { Save, RefreshCw, UserRound } from 'lucide-react'

import { useAuth } from '../../contexts/AuthContext'
import { getClient, updateClient } from '../../services/clientService'

import type { Client, ClientUpdate } from '../../types/business'

interface ProfileForm {
  first_name: string
  last_name: string
  phone: string
  email: string
  address: string
}

const initialForm: ProfileForm = {
  first_name: '',
  last_name: '',
  phone: '',
  email: '',
  address: '',
}

const ClientProfilePage = () => {
  const { user } = useAuth()

  const [profile, setProfile] = useState<Client | null>(null)
  const [form, setForm] = useState<ProfileForm>(initialForm)

  const [isLoading, setIsLoading] = useState(true)
  const [isSaving, setIsSaving] = useState(false)

  const [error, setError] = useState<string | null>(null)
  const [success, setSuccess] = useState<string | null>(null)

  const loadProfile = async () => {
    if (user?.client_id === null || user?.client_id === undefined) {
      setError('Aucun profil client associé à ce compte.')
      setIsLoading(false)
      return
    }

    setIsLoading(true)
    setError(null)

    try {
      const data = await getClient(user.client_id)

      setProfile(data)
      setForm({
        first_name: data.first_name,
        last_name: data.last_name,
        phone: data.phone,
        email: data.email ?? '',
        address: data.address ?? '',
      })
    } catch {
      setError('Impossible de récupérer votre profil.')
    } finally {
      setIsLoading(false)
    }
  }

  useEffect(() => {
    void loadProfile()
  }, [user?.client_id])

  const handleChange = (
    field: keyof ProfileForm,
    value: string,
  ) => {
    setForm((current) => ({
      ...current,
      [field]: value,
    }))

    setSuccess(null)
  }

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()

    if (!profile || user?.client_id === null || user?.client_id === undefined) {
      setError('Profil client introuvable.')
      return
    }

    if (form.first_name.trim().length < 2) {
      setError('Le prénom doit contenir au moins 2 caractères.')
      return
    }

    if (form.last_name.trim().length < 2) {
      setError('Le nom doit contenir au moins 2 caractères.')
      return
    }

    if (form.phone.trim().length < 8 || form.phone.trim().length > 20) {
      setError('Le numéro de téléphone doit contenir entre 8 et 20 caractères.')
      return
    }

    setIsSaving(true)
    setError(null)
    setSuccess(null)

    const payload: ClientUpdate = {
      first_name: form.first_name.trim(),
      last_name: form.last_name.trim(),
      phone: form.phone.trim(),
      email: form.email.trim() || null,
      address: form.address.trim() || null,
    }

    try {
      const updatedProfile = await updateClient(
        user.client_id,
        payload,
      )

      setProfile(updatedProfile)

      setForm({
        first_name: updatedProfile.first_name,
        last_name: updatedProfile.last_name,
        phone: updatedProfile.phone,
        email: updatedProfile.email ?? '',
        address: updatedProfile.address ?? '',
      })

      setSuccess('Votre profil a été mis à jour avec succès.')
    } catch {
      setError(
        'Une erreur est survenue lors de la mise à jour de votre profil.',
      )
    } finally {
      setIsSaving(false)
    }
  }

  if (isLoading) {
    return (
      <div className="rounded-xl border border-slate-200 bg-white p-10 text-center text-slate-500">
        Chargement de votre profil...
      </div>
    )
  }

  if (error && !profile) {
    return (
      <div className="rounded-xl border border-red-200 bg-red-50 p-6">
        <p className="font-medium text-red-700">{error}</p>

        <button
          type="button"
          onClick={() => void loadProfile()}
          className="mt-3 text-sm font-semibold text-red-700 underline"
        >
          Réessayer
        </button>
      </div>
    )
  }

  const fields: {
    name: keyof ProfileForm
    label: string
    type: string
    required: boolean
    placeholder: string
  }[] = [
    {
      name: 'first_name',
      label: 'Prénom',
      type: 'text',
      required: true,
      placeholder: 'Votre prénom',
    },
    {
      name: 'last_name',
      label: 'Nom',
      type: 'text',
      required: true,
      placeholder: 'Votre nom',
    },
    {
      name: 'phone',
      label: 'Téléphone',
      type: 'tel',
      required: true,
      placeholder: 'Votre numéro de téléphone',
    },
    {
      name: 'email',
      label: 'Adresse email',
      type: 'email',
      required: false,
      placeholder: 'Votre adresse email',
    },
    {
      name: 'address',
      label: 'Adresse',
      type: 'text',
      required: false,
      placeholder: 'Votre adresse',
    },
  ]

  return (
    <div className="mx-auto max-w-4xl space-y-8">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">
          Mon profil
        </h1>

        <p className="mt-2 text-slate-500">
          Consultez et modifiez vos informations personnelles.
        </p>
      </div>

      <div className="rounded-xl border border-slate-200 bg-white shadow-sm">
        <div className="flex items-center gap-4 border-b border-slate-100 p-6">
          <div className="rounded-full bg-blue-50 p-4">
            <UserRound size={28} className="text-blue-600" />
          </div>

          <div>
            <h2 className="font-semibold text-slate-900">
              {profile?.first_name} {profile?.last_name}
            </h2>

            <p className="text-sm text-slate-500">
              {user?.email}
            </p>

            <p className="mt-1 text-xs text-slate-400">
              Identifiant client : {profile?.id}
            </p>
          </div>
        </div>

        <form onSubmit={handleSubmit} className="space-y-6 p-6">
          {error && (
            <div className="rounded-lg border border-red-200 bg-red-50 p-3 text-sm text-red-700">
              {error}
            </div>
          )}

          {success && (
            <div className="rounded-lg border border-emerald-200 bg-emerald-50 p-3 text-sm text-emerald-700">
              {success}
            </div>
          )}

          <div className="grid gap-5 md:grid-cols-2">
            {fields.map((field) => (
              <div
                key={field.name}
                className={field.name === 'address' ? 'md:col-span-2' : ''}
              >
                <label
                  htmlFor={field.name}
                  className="mb-2 block text-sm font-medium text-slate-700"
                >
                  {field.label}
                  {field.required && (
                    <span className="ml-1 text-red-500">*</span>
                  )}
                </label>

                <input
                  id={field.name}
                  type={field.type}
                  value={form[field.name]}
                  onChange={(event) =>
                    handleChange(field.name, event.target.value)
                  }
                  placeholder={field.placeholder}
                  required={field.required}
                  minLength={
                    field.name === 'first_name' ||
                    field.name === 'last_name'
                      ? 2
                      : field.name === 'phone'
                        ? 8
                        : undefined
                  }
                  maxLength={field.name === 'phone' ? 20 : undefined}
                  disabled={isSaving}
                  className="w-full rounded-lg border border-slate-300 px-4 py-3 text-sm outline-none transition focus:border-blue-500 focus:ring-2 focus:ring-blue-100 disabled:bg-slate-100"
                />
              </div>
            ))}
          </div>

          <div className="flex flex-wrap justify-end gap-3 border-t border-slate-100 pt-5">
            <button
              type="button"
              onClick={() => void loadProfile()}
              disabled={isSaving}
              className="inline-flex items-center gap-2 rounded-lg border border-slate-300 px-5 py-2.5 text-sm font-medium text-slate-700 transition hover:bg-slate-50 disabled:opacity-50"
            >
              <RefreshCw size={16} />
              Réinitialiser
            </button>

            <button
              type="submit"
              disabled={isSaving}
              className="inline-flex items-center gap-2 rounded-lg bg-blue-600 px-5 py-2.5 text-sm font-semibold text-white transition hover:bg-blue-700 disabled:cursor-not-allowed disabled:opacity-50"
            >
              <Save size={16} />
              {isSaving ? 'Enregistrement...' : 'Enregistrer'}
            </button>
          </div>
        </form>
      </div>
    </div>
  )
}

export default ClientProfilePage
