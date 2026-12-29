
import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router'
import {
  Package,
  History,
  ArrowRight,
  RefreshCw,
  Truck,
} from 'lucide-react'

import { getPackages } from '../../services/packageService'
import { getDeliveryHistory } from '../../services/historyService'

import type {
  Package as PackageType,
  DeliveryHistory,
} from '../../types/business'

const DeliveryDashboard = () => {
  const navigate = useNavigate()

  const [packages, setPackages] = useState<PackageType[]>([])
  const [history, setHistory] = useState<DeliveryHistory[]>([])

  const [isLoading, setIsLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  const loadDashboard = async () => {
    setIsLoading(true)
    setError(null)

    try {
      const [packagesData, historyData] = await Promise.all([
        getPackages(),
        getDeliveryHistory(),
      ])

      setPackages(packagesData)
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
  }, [])

  const statusCounts = packages.reduce<Record<string, number>>(
    (counts, currentPackage) => {
      const status = currentPackage.status || 'Non renseigné'

      counts[status] = (counts[status] ?? 0) + 1

      return counts
    },
    {},
  )

  const sections = [
    {
      title: 'Mes colis assignés',
      description: 'Consulter les colis qui vous sont attribués.',
      icon: Package,
      path: '/delivery/packages',
    },
    {
      title: 'Historique',
      description: 'Consulter les événements de vos livraisons.',
      icon: History,
      path: '/delivery/history',
    },
  ]

  const stats = [
    {
      label: 'Colis assignés',
      value: packages.length,
      icon: Package,
      color: 'text-blue-600',
      background: 'bg-blue-50',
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
            Tableau de bord Livreur
          </h1>

          <p className="mt-2 text-slate-500">
            Consultez vos missions et suivez vos livraisons.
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
          <div className="grid gap-5 sm:grid-cols-2">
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
            <div className="flex items-center gap-2">
              <Truck size={20} className="text-blue-600" />
              <h2 className="text-lg font-semibold text-slate-900">
                Répartition de mes colis
              </h2>
            </div>

            {Object.keys(statusCounts).length === 0 ? (
              <div className="rounded-xl border border-slate-200 bg-white p-6 text-sm text-slate-500">
                Aucun colis ne vous est actuellement assigné.
              </div>
            ) : (
              <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
                {Object.entries(statusCounts).map(([status, count]) => (
                  <div
                    key={status}
                    className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm"
                  >
                    <p className="text-sm text-slate-500">{status}</p>
                    <p className="mt-2 text-2xl font-bold text-slate-900">
                      {count}
                    </p>
                    <p className="mt-1 text-xs text-slate-400">
                      {count > 1 ? 'colis' : 'colis'}
                    </p>
                  </div>
                ))}
              </div>
            )}
          </section>

          <section className="space-y-4">
            <h2 className="text-lg font-semibold text-slate-900">
              Accès rapide
            </h2>

            <div className="grid gap-5 md:grid-cols-2">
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

export default DeliveryDashboard
