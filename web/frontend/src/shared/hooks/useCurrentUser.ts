import { useQuery } from '@tanstack/react-query'
import { fetchCurrentUser } from '../utils/auth'
import { authKeys } from '../utils/queryKeys'

// `data` is null without a session and otherwise contains the current user.
export function useCurrentUser() {
  return useQuery({ queryKey: authKeys.currentUser, queryFn: fetchCurrentUser })
}
