import { IconButton } from "@chakra-ui/react"
import { BsThreeDotsVertical } from "react-icons/bs"
import { MenuContent, MenuRoot, MenuTrigger } from "../ui/menu"

import type { CvPublic } from "@/client"
import DeleteCv from "../CVs/DeleteCv"
import EditCv from "../CVs/EditCv"


interface CvActionsMenuProps {
  cv: CvPublic
}

export const CvActionsMenu = ({ cv }: CvActionsMenuProps) => {
  return (
    <MenuRoot>
      <MenuTrigger asChild>
        <IconButton variant="ghost" color="inherit">
          <BsThreeDotsVertical />
        </IconButton>
      </MenuTrigger>
      <MenuContent>
        <EditCv cv={cv} />
        <DeleteCv id={cv.id} />
      </MenuContent>
    </MenuRoot>
  )
} 