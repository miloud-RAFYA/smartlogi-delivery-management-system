import { LogOut, UserCircle } from 'lucide-react'
import { useNavigate } from 'react-router'
import { useAuth } from '../../contexts/AuthContext'

const Header = () => {
  const { user, logout } = useAuth()
  const navigate = useNavigate()

  const handleLogout = () => {
    logout()
    navigate('/login', { replace: true })
  }

  return (
    <header className="flex h-16 items-center justify-between border-b border-slate-200 bg-white px-6">
      <div>
        <h2 className="text-lg font-semibold text-slate-800">
          Espace de travail
        </h2>
      </div>

      <div className="flex items-center gap-5">
        <div className="flex items-center gap-2">
          <UserCircle size={22} className="text-slate-500" />

          <div>
            <p className="text-sm font-medium text-slate-800">
              {user?.email ?? 'Utilisateur'}
            </p>

            <p className="text-xs text-slate-500">
              {user?.role ?? 'Non connecté'}
            </p>
          </div>
        </div>

        <button
          type="button"
          onClick={handleLogout}
          className="flex items-center gap-2 rounded-lg border border-slate-200 px-3 py-2 text-sm font-medium text-slate-600 transition-colors hover:bg-red-50 hover:text-red-600"
        >
          <LogOut size={17} />
          Déconnexion
        </button>
      </div>
    </header>
  )
}

export default Header