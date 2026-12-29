
import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router'
import {
  Package,
  Users,
  History,
  ArrowRight,
  RefreshCw,
} from 'lucide-react'

import { useAuth } from '../../contexts/AuthContext'
import { getPackages } from '../../services/packageService'
import { getRecipientsByClient } from '../../services/recipientService'
import { getDeliveryHistory } from '../../services/historyService'

import type {
  Package as PackageType,
  Recipient,
  DeliveryHistory,
} from '../../types/business'

const ClientDashboard = () => {
  const { user } = useAuth()
  const navigate = useNavigate()

  const [packages, setPackages] = useState<PackageType[]>([])
  const [recipients, setRecipients] = useState<Recipient[]>([])
  const [history, setHistory] = useState<DeliveryHistory[]>([])

  const [isLoading, setIsLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  const loadDashboard = async () => {
    if (user?.client_id === null || user?.client_id === undefined) {
      setError('Aucun profil client associé à ce compte.')
      setIsLoading(false)
      return
    }

    setIsLoading(true)
    setError(null)

    try {
      const [packagesData, recipientsData, historyData] =
        await Promise.all([
          getPackages(),
          getRecipientsByClient(user.client_id),
          getDeliveryHistory(),
        ])

      setPackages(packagesData)
      setRecipients(recipientsData)
      setHistory(historyData)
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : 'Impossible de charger les données du tableau de bord.',
      )
    } finally {
      setIsLoading(false)
    }
  }

  useEffect(() => {
    void loadDashboard()
  }, [user?.client_id])

  const sections = [
    {
      title: 'Mes colis',
      description: 'Consulter vos expéditions et leur statut.',
      icon: Package,
      path: '/client/packages',
    },
    {
      title: 'Destinataires',
      description: 'Consulter et modifier vos destinataires.',
      icon: Users,
      path: '/client/recipients',
    },
    {
      title: 'Historique',
      description: 'Consulter les événements de vos livraisons.',
      icon: History,
      path: '/client/history',
    },
  ]

  const stats = [
    {
      label: 'Total des colis',
      value: packages.length,
      icon: Package,
      color: 'text-blue-600',
      background: 'bg-blue-50',
    },
    {
      label: 'Destinataires',
      value: recipients.length,
      icon: Users,
      color: 'text-violet-600',
      background: 'bg-violet-50',
    },
    {
      label: 'Événements historiques',
      value: history.length,
      icon: History,
      color: 'text-emerald-600',
      background: 'bg-emerald-50',
    },
  ]

  return (
    <div className="space-y-8">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">
            Tableau de bord Client
          </h1>

          <p className="mt-2 text-slate-500">
            Bienvenue dans votre espace SmartLogi.
          </p>
        </div>

        <button
          type="button"
          onClick={() => void loadDashboard()}
          disabled={isLoading}
          className="inline-flex items-center gap-2 rounded-lg border border-slate-200 bg-white px-4 py-2 text-sm font-medium text-slate-700 transition hover:bg-slate-50 disabled:cursor-not-allowed disabled:opacity-50"
        >
          <RefreshCw size={16} className={isLoading ? 'animate-spin' : ''} />
          Actualiser
        </button>
      </div>

      {isLoading ? (
        <div className="rounded-xl border border-slate-200 bg-white p-10 text-center text-slate-500">
          Chargement des données...
        </div>
      ) : error ? (
        <div className="rounded-xl border border-red-200 bg-red-50 p-5">
          <p className="font-medium text-red-700">{error}</p>
          <button
            type="button"
            onClick={() => void loadDashboard()}
            className="mt-3 text-sm font-semibold text-red-700 underline"
          >
            Réessayer
          </button>
        </div>
      ) : (
        <>
          <div className="grid gap-5 sm:grid-cols-2 xl:grid-cols-3">
            {stats.map((stat) => {
              const Icon = stat.icon

              return (
                <div
                  key={stat.label}
                  className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm"
                >
                  <div className="flex items-center justify-between">
                    <div>
                      <p className="text-sm text-slate-500">{stat.label}</p>
                      <p className="mt-2 text-3xl font-bold text-slate-900">
                        {stat.value}
                      </p>
                    </div>

                    <div className={`rounded-xl p-3 ${stat.background}`}>
                      <Icon size={24} className={stat.color} />
                    </div>
                  </div>
                </div>
              )
            })}
          </div>

          <section className="space-y-4">
            <h2 className="text-lg font-semibold text-slate-900">
              Accès rapide
            </h2>

            <div className="grid gap-5 md:grid-cols-2 xl:grid-cols-3">
              {sections.map((section) => {
                const Icon = section.icon

                return (
                  <button
                    key={section.title}
                    type="button"
                    onClick={() => navigate(section.path)}
                    className="group rounded-xl border border-slate-200 bg-white p-6 text-left shadow-sm transition hover:-translate-y-1 hover:border-blue-300 hover:shadow-md"
                  >
                    <div className="mb-4 flex items-center justify-between">
                      <Icon size={28} className="text-blue-600" />
                      <ArrowRight
                        size={18}
                        className="text-slate-400 transition group-hover:translate-x-1 group-hover:text-blue-600"
                      />
                    </div>

                    <h3 className="font-semibold text-slate-800">
                      {section.title}
                    </h3>

                    <p className="mt-2 text-sm text-slate-500">
                      {section.description}
                    </p>
                  </button>
                )
              })}
            </div>
          </section>
        </>
      )}
    </div>
  )
}

export default ClientDashboard
