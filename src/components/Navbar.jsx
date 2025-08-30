import { Button } from './ui/Button';
import { Moon, Sun } from 'lucide-react';
import { Link } from 'react-router-dom';

export function Navbar({ isDark, toggleDark }) {
  return (
    <nav className="border-b bg-[#ffff]">
      <div className="container mx-auto px-4 py-4 flex items-center justify-between">
        <div className="flex items-center gap-2">
          <img src="/logo.svg" alt="Study Buddy Logo" className="w-12 h-12" />
          <div className="flex gap-8 ml-8">
            <a href="/" className="font-medium">
              Home
            </a>
            <div className="relative group">
              <button className="font-medium flex items-center gap-1">
                Tools
                <svg
                  className="w-4 h-4"
                  viewBox="0 0 20 20"
                  fill="currentColor"
                >
                  <path
                    fillRule="evenodd"
                    d="M5.293 7.293a1 1 0 011.414 0L10 10.586l3.293-3.293a1 1 0 111.414 1.414l-4 4a1 1 0 01-1.414 0l-4-4a1 1 0 010-1.414z"
                    clipRule="evenodd"
                  />
                </svg>
              </button>
            </div>
            <a href="/about" className="font-medium">
              About Us
            </a>
            <a href="/contact" className="font-medium">
              Contact US
            </a>
          </div>
        </div>
        <div className="flex items-center gap-4">
          <Link to="/signin">
            <Button variant="outline" size="sm">
              Login
            </Button>
          </Link>
          <Link to="/signup">
            <Button variant="outline" size="sm">
              Sign Up
            </Button>
          </Link>
          <Button
            variant="ghost"
            size="icon"
            onClick={toggleDark}
            className="rounded-full"
          >
            {isDark ? (
              <Sun className="h-5 w-5" />
            ) : (
              <Moon className="h-5 w-5" />
            )}
          </Button>
        </div>
      </div>
    </nav>
  );
}
export default Navbar;