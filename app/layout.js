import './globals.css'
import { Inter } from 'next/font/google'

const inter = Inter({ subsets: ['latin'] })

export const metadata = {
  title: 'GNSim - Global Navigation Satellite System Simulator',
  description: 'A comprehensive GNSS simulation tool covering orbits, signal propagation, and position estimation.',
}

export default function RootLayout({ children }) {
  return (
    <html lang="en">
      <body className={inter.className}>{children}</body>
    </html>
  )
}
