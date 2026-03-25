import { Link, Outlet, useLocation } from 'react-router-dom';
import { Home, Settings, Users, GitBranch } from 'lucide-react';
import ThemeToggle from './ThemeToggle';

export default function AppLayout() {
  const location = useLocation();

  const navItems = [
    { path: '/', icon: Home, label: '首页' },
    { path: '/role-cards', icon: Users, label: '角色卡库' },
    { path: '/flow-templates', icon: GitBranch, label: '流程模板' },
    { path: '/settings', icon: Settings, label: '设置' },
  ];

  return (
    <>
      {/* 固定顶部导航栏 */}
      <nav className="fixed top-0 left-0 right-0 z-50 glass-nav">
        <div className="max-w-6xl mx-auto px-4 h-14 flex items-center justify-between">
          {/* 左侧: Logo */}
          <Link
            to="/"
            className="text-xl font-bold bg-gradient-to-r from-blue-400 to-purple-500 bg-clip-text text-transparent hover:scale-105 transition-all duration-200"
          >
            AI 研究讨论室
          </Link>

          {/* 右侧: 导航按钮 */}
          <div className="flex items-center gap-1">
            <ThemeToggle />
            {navItems.map(({ path, icon: Icon, label }) => {
              const isActive = path === '/' ? location.pathname === '/' : location.pathname.startsWith(path);
              return (
                <Link
                  key={path}
                  to={path}
                  className={`flex items-center gap-1.5 px-3 py-2 rounded-lg text-sm transition-all duration-200 ${
                    isActive
                      ? 'text-blue-400 bg-white/5 shadow-[inset_0_-2px_0_#3B82F6]'
                      : 'text-gray-400 hover:text-gray-200 hover:bg-white/5 hover:scale-[1.03]'
                  }`}
                  title={label}
                >
                  <Icon size={18} />
                  <span className="hidden sm:inline">{label}</span>
                </Link>
              );
            })}
          </div>
        </div>
        {/* 底部渐变光线 */}
        <div className="h-px bg-gradient-to-r from-transparent via-blue-500/20 to-transparent" />
      </nav>

      {/* 页面内容，为导航栏留出空间 */}
      <div className="pt-14">
        <Outlet />
      </div>
    </>
  );
}
