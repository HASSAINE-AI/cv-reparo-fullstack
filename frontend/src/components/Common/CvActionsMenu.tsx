import { IconButton, MenuItem } from "@chakra-ui/react";
import { useNavigate } from "@tanstack/react-router";
import { BsThreeDotsVertical } from "react-icons/bs";
import { FiEye } from "react-icons/fi";
import { MenuContent, MenuRoot, MenuTrigger } from "../ui/menu";

import type { CvPublic } from "@/client";
import DeleteCv from "../CVs/DeleteCv";
import EditCv from "../CVs/EditCv";

interface CvActionsMenuProps {
  cv: CvPublic;
}

export const CvActionsMenu = ({ cv }: CvActionsMenuProps) => {
  const navigate = useNavigate();

  return (
    <MenuRoot>
      <MenuTrigger asChild>
        <IconButton variant="ghost" color="inherit">
          <BsThreeDotsVertical />
        </IconButton>
      </MenuTrigger>
      <MenuContent>
        <MenuItem
          value="view"
          onClick={() => navigate({ to: `/cvs/${cv.id}` })}
        >
          <FiEye style={{ marginRight: "8px" }} />
          View CV
        </MenuItem>
        <EditCv cv={cv} />
        <DeleteCv id={cv.id} />
      </MenuContent>
    </MenuRoot>
  );
};
